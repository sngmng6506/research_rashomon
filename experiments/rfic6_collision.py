import numpy as np

def energy(y, x, excluded):
    n,d=x.shape
    keep=[i for i in range(d) if i not in excluded]
    codes=x[:,keep] @ (1<<np.arange(len(keep)))
    M=1<<len(keep)
    s=np.bincount(codes,weights=y,minlength=M)
    return M*(s@s-y@y)/(n*(n-1))

def run():
    rng=np.random.default_rng(20261207)
    for d in (4,8,12):
        for n in (128,512):
            out=[]
            for _ in range(200):
                x=rng.integers(0,2,(n,d)); z=2*x-1
                y=.6*z[:,0]*z[:,2:].prod(1)+.3*z[:,1]*z[:,2:].prod(1)+.4*z[:,0]*z[:,1]+rng.normal(0,.3,n)
                c=energy(y,x,[0,1]); a=energy(y,x,[1])-c; b=energy(y,x,[0])-c
                out.append([a,b,a-b])
            e=np.array(out)-[.36,.09,.27]
            print(d,n,*(f'{v:.5f}' for v in np.sqrt(np.mean(e**2,axis=0))),f'{np.mean(np.array(out)[:,2]>0):.3f}')
if __name__=='__main__':run()
