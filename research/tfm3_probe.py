"""Source-aligned TabICLv2 intermediate readout smoke test; no predictor head.
python research/tfm3_probe.py --self-test
python research/tfm3_probe.py --checkpoint path/to/official.ckpt --device cpu
Real checkpoint path not yet tested. Use only trusted official checkpoint.
"""
import argparse
import hashlib
from pathlib import Path
import torch
from torch import nn


def role_pool(states, mapping, d):
    # states [B,N,G,H], mapping [G,R] with -1 for padding
    if states.ndim != 4 or mapping.ndim != 2 or states.shape[2] != mapping.shape[0]:
        raise ValueError('group axis mismatch')
    if ((mapping < -1) | (mapping >= d)).any():
        raise ValueError('invalid original column index')
    pooled = torch.cat([states.mean(1), states.std(1, unbiased=False)], dim=-1)
    roles = []
    for idx in mapping.T:
        keep = idx >= 0
        target = idx[keep]
        count = torch.bincount(target, minlength=d)
        result = pooled.new_zeros(pooled.shape[0], d, pooled.shape[-1])
        result.index_add_(1, target, pooled[:, keep])
        roles.append(result / count.clamp_min(1)[None, :, None])
    if torch.unique(mapping[mapping >= 0]).numel() != d:
        raise ValueError('some original features absent')
    return torch.cat(roles, dim=-1)


@torch.inference_mode()
def extract(model, X, y):
    # Numeric iid regression tables only; manual standardization, not sklearn ensemble parity.
    if X.ndim != 3 or y.shape != X.shape[:2] or not torch.isfinite(X).all() or not torch.isfinite(y).all():
        raise ValueError('expected finite [B,N,d] X and [B,N] y')
    if (y.std(1, unbiased=False) <= 1e-8).any():
        raise ValueError('degenerate outcome')
    if model.training:
        raise ValueError('eval mode required')
    d = X.shape[-1]
    col, row = model.col_embedder, model.row_interactor
    X = (X-X.mean(1, keepdim=True))/X.std(1, keepdim=True, unbiased=False).clamp_min(1e-8)
    y = (y-y.mean(1, keepdim=True))/y.std(1, keepdim=True, unbiased=False)
    ids = torch.arange(1,d+1,device=X.device,dtype=X.dtype).view(1,1,d)
    mapping = col.feature_grouping(ids)[0,0].long()-1
    # Explicit private path, with model in eval mode; avoids inference offload machinery.
    z = col._train_forward(X, y, d=None, embed_with_test=False)
    C = row.num_cls
    if z.shape[2] != C+mapping.shape[0]:
        raise ValueError('CLS/group layout differs from audited implementation')
    result = {'column': role_pool(z[:,:,C:], mapping, d)}
    cls = row.cls_tokens.expand(z.shape[0],z.shape[1],C,z.shape[-1]).to(z)
    z = torch.cat([cls,z[:,:,C:]],dim=2)
    for k,block in enumerate(row.tf_row.blocks[:-1]):
        z = block(z,key_padding_mask=None,rope=row.tf_row.rope)
        result[f'row_{k+1}'] = role_pool(z[:,:,C:],mapping,d)
    if not all(torch.isfinite(a).all() for a in result.values()):
        raise ValueError('nonfinite embedding')
    return result


def self_test():
    # Synthetic indexing and interface test, not a pretrained network.
    torch.manual_seed(7213)
    for d in (1,2,7,16,32):
        for mode in ('same','pad','none'):
            class Col(nn.Module):
                def feature_grouping(self,x):
                    if mode=='none': return x.unsqueeze(-1)
                    if mode=='same':
                        j=torch.arange(d,device=x.device)
                        return torch.stack([x[:,:,(j+2**i)%d] for i in range(3)],-1)
                    return torch.nn.functional.pad(x,(0,(-d)%3)).reshape(*x.shape[:2],-1,3)
                def _train_forward(self,x,y,d=None,embed_with_test=False):
                    a=self.feature_grouping(x); return torch.nn.functional.pad(a,(0,0,1,0))
            class Block(nn.Module):
                def forward(self,x,**kw): return x+1
            class Row(nn.Module):
                def __init__(self):
                    super().__init__(); self.num_cls=1
                    self.cls_tokens=nn.Parameter(torch.zeros(1,1 if mode=='none' else 3))
                    self.tf_row=nn.Module();self.tf_row.blocks=nn.ModuleList([Block(),Block()]);self.tf_row.rope=None
            model=nn.Module();model.col_embedder=Col();model.row_interactor=Row();model.eval()
            x=torch.randn(2,12,d);y=torch.randn(2,12);out=extract(model,x,y)
            assert set(out)=={'column','row_1'} and all(a.shape[:2]==(2,d) for a in out.values())
            p=torch.randperm(12); other=extract(model,x[:,p],y[:,p])
            for k in out: torch.testing.assert_close(out[k],other[k],atol=1e-6,rtol=1e-6)
            mapping=model.col_embedder.feature_grouping(torch.arange(1,d+1).view(1,1,d))[0,0]-1
            # Independent loop reference, including padding and repeated groups.
            s=torch.randn(2,5,mapping.shape[0],4); expected=[]
            for r in range(mapping.shape[1]):
                a=torch.cat([s.mean(1),s.std(1,unbiased=False)],-1); vals=[]
                for i in range(d):
                    v=a[:,mapping[:,r]==i]; vals.append(v.mean(1) if v.shape[1] else torch.zeros(2,8))
                expected.append(torch.stack(vals,1))
            torch.testing.assert_close(role_pool(s,mapping,d),torch.cat(expected,-1))
    print('15 synthetic interface/pooling cases PASS; no real TFM tested')


def main():
    p=argparse.ArgumentParser();p.add_argument('--self-test',action='store_true');p.add_argument('--checkpoint',type=Path);p.add_argument('--device',default='cpu');args=p.parse_args()
    if args.self_test: self_test()
    if args.checkpoint:
        from tabicl._model.tabicl import TabICL
        ck=torch.load(args.checkpoint,map_location='cpu',weights_only=True)
        model=TabICL(**ck['config']);model.load_state_dict(ck['state_dict'],strict=True);model.to(args.device).eval().requires_grad_(False)
        print('checkpoint sha256',hashlib.file_digest(args.checkpoint.open('rb'),'sha256').hexdigest())
        torch.manual_seed(7213);x=torch.randn(1,128,16,device=args.device);y=x[:,:,0]+x[:,:,1]*x[:,:,2]
        print({k:tuple(v.shape) for k,v in extract(model,x,y).items()})
    elif not args.self_test: p.error('provide --self-test or --checkpoint')
if __name__=='__main__': main()
