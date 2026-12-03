import numpy as np
import json
import argparse
from pathlib import Path

# Fixed before evaluation; independent Gaussian sequence coordinates.
# Each task has one unit-variance observation noise per coefficient per sample.
P,K,N,NS,REPS,SEED=64,4,128,64,30000,71329
rng=np.random.default_rng(SEED)
ns=N-NS
vs,ve,vfull=1/NS,1/ns,1/N
results={}
for name,k,amp in [('strong_sparse',4,.5),('dense',64,.125),('weak_sparse',4,.125),('null',0,0.)]:
    # Random support, but coordinate symmetry permits fixed support.
    theta=np.zeros(P);theta[:k]=amp
    M=float(theta@theta)
    a=theta+rng.normal(0,np.sqrt(vs),(REPS,P))
    z=theta+rng.normal(0,np.sqrt(ve),(REPS,P))
    chosen=np.argpartition(abs(a),-K,axis=1)[:,-K:]
    zsel=np.take_along_axis(z,chosen,axis=1)
    C=(theta[chosen]**2).sum(axis=1)
    selected=(zsel**2-ve).sum(axis=1)
    direct_selected=(np.take_along_axis(z**2-ve,chosen,axis=1)).sum(axis=1)
    assert np.array_equal(selected,direct_selected)
    full=((NS*a+ns*z)/N)**2-vfull
    full=full.sum(axis=1)
    # Fixed unsupervised candidate set; expected capture K/P for uniformly random support.
    fixed_indices=np.argpartition(rng.random((REPS,P)),K,axis=1)[:,:K]
    fixed=np.take_along_axis(((NS*a+ns*z)/N)**2-vfull,fixed_indices,axis=1).sum(axis=1)
    cf=(theta[fixed_indices]**2).sum(axis=1)
    exact_sel=float(np.mean((M-C)**2+4*ve*C+2*K*ve**2))
    exact_full=4*vfull*M+2*P*vfull**2
    mse=lambda v:float(np.mean((v-M)**2))
    errdiff=(selected-M)**2-(full-M)**2
    results[name]={'M':M,'capture':float(C.mean()),'fixed_capture':float(cf.mean()),'selected_mse':mse(selected),'selected_conditional_mse':exact_sel,'direct_full_mse':mse(full),'direct_full_exact_mse':exact_full,'fixed_mse':mse(fixed),'mse_difference_mc_se':float(errdiff.std(ddof=1)/np.sqrt(REPS))}
    print(name, results[name])
print('matched selected baseline: elementwise equality across',4*REPS,'tasks')
parser=argparse.ArgumentParser()
parser.add_argument('--output',type=Path)
args=parser.parse_args()
record={'settings':{'p':P,'k':K,'n':N,'n_selection':NS,'replicates':REPS,'seed':SEED,'numpy':np.__version__},'results':results}
if args.output: args.output.write_text(json.dumps(record,indent=2)+'\n')
