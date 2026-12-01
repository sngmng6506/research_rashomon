"""CatBoost interface diagnostic; no claim of deployment restriction or universal Rashomon coverage."""
import hashlib
import json
import sys
import numpy as np
import sklearn
import catboost
from catboost import CatBoostRegressor
from sklearn.datasets import load_diabetes
from sklearn.model_selection import train_test_split

SEED = 2026
MEMBERS = 8
FEATURES = ('bmi', 'bp')


def main():
    ds = load_diabetes()
    X, y = ds.data, ds.target
    train, test = train_test_split(np.arange(len(y)), test_size=.4, random_state=SEED)
    y = (y - y[train].mean()) / y[train].std()
    a, b = X[test], y[test]
    model = CatBoostRegressor(iterations=600, depth=4, learning_rate=.03,
                              loss_function='RMSE', posterior_sampling=True,
                              random_seed=SEED, thread_count=1,
                              verbose=False, allow_writing_files=False)
    model.fit(X[train], y[train])
    def evaluate(x, target):
        member = model.virtual_ensembles_predict(x, prediction_type='VirtEnsembles',
                                                   virtual_ensembles_count=MEMBERS, thread_count=1)
        summary = model.virtual_ensembles_predict(x, prediction_type='TotalUncertainty',
                                                    virtual_ensembles_count=MEMBERS, thread_count=1)
        assert member.shape == (len(x), MEMBERS, 1)
        member = member[:, :, 0]
        assert summary.shape == (len(x), 2)
        mean_err = float(np.max(np.abs(member.mean(axis=1)-summary[:,0])))
        var_err = float(np.max(np.abs(member.var(axis=1)-summary[:,1])))
        assert mean_err < 1e-10 and var_err < 1e-10
        losses = (member-target[:,None])**2
        reconstructed = (summary[:,0]-target)**2+summary[:,1]
        err = float(np.max(np.abs(reconstructed-losses.mean(axis=1))))
        assert err < 1e-10
        # For M equally weighted members: |f_i-mean| <= sqrt(M-1)*sd.
        # Independent pointwise envelopes, valid even without member correspondence.
        radius = np.sqrt((MEMBERS-1)*np.maximum(summary[:,1],0))
        residual = np.abs(summary[:,0]-target)
        low = np.maximum(residual-radius,0)**2
        high = (residual+radius)**2
        lower, upper = float(low.mean()), float(high.mean())
        assert (losses.mean(axis=0)>=lower-1e-10).all() and (losses.mean(axis=0)<=upper+1e-10).all()
        return losses.mean(axis=0), float(reconstructed.mean()), [mean_err,var_err,err], [lower,upper]
    original, original_summary, errors, original_bounds = evaluate(a, b)
    rows = []
    n = len(test)
    for name in FEATURES:
        j = ds.feature_names.index(name)
        switched = np.repeat(a, n, axis=0)
        switched[:,j] = np.tile(a[:,j], n)
        switched_risk, switched_summary, errs, bounds = evaluate(switched, np.repeat(b,n))
        pfi = switched_risk-original
        reconstructed = switched_summary-original_summary
        assert abs(pfi.mean()-reconstructed)<1e-10
        rows.append(dict(feature=name, member_pfi=pfi.tolist(), mean_pfi=float(pfi.mean()), summary_mean_pfi=reconstructed, member_pfi_sd=float(pfi.std()), min_pfi=float(pfi.min()), max_pfi=float(pfi.max()), numerical_errors=errs, summary_switched_risk_bounds=bounds))
    contrast = np.array(rows[0]['member_pfi'])-np.array(rows[1]['member_pfi'])
    # Added after the first run: descriptive envelope, not a preregistered test.
    bounds = [rows[0]['summary_switched_risk_bounds'][0]-rows[1]['summary_switched_risk_bounds'][1], rows[0]['summary_switched_risk_bounds'][1]-rows[1]['summary_switched_risk_bounds'][0]]
    assert contrast.min()>=bounds[0]-1e-10 and contrast.max()<=bounds[1]+1e-10
    # Post-hoc sharp finite-query check: hold all member predictions at ORIGINAL
    # test inputs fixed, and match pointwise mean/variance at all hybrid inputs.
    # Compatible arbitrary functions, not necessarily CatBoost virtual models.
    switched_arrays = []
    for name in FEATURES:
        j = ds.feature_names.index(name)
        switched = np.repeat(a, n, axis=0)
        switched[:,j] = np.tile(a[:,j], n)
        switched_arrays.append(switched)
    unique, inverse = np.unique(np.concatenate([a]+switched_arrays), axis=0, return_inverse=True)
    actual = model.virtual_ensembles_predict(unique, prediction_type='VirtEnsembles', virtual_ensembles_count=MEMBERS, thread_count=1)[:,:,0]
    summary = model.virtual_ensembles_predict(unique, prediction_type='TotalUncertainty', virtual_ensembles_count=MEMBERS, thread_count=1)
    count = np.zeros(len(unique)); sum_y = np.zeros(len(unique))
    t = np.repeat(b,n)
    for sign,ix in zip([1,-1],np.split(inverse[n:],2)):
        np.add.at(count,ix,sign)
        np.add.at(sum_y,ix,sign*t)
    fixed = np.zeros(len(unique), dtype=bool); fixed[inverse[:n]]=True
    mu=summary[:,0]; var=np.maximum(summary[:,1],0); rad=np.sqrt((MEMBERS-1)*var)
    lo,hi=mu-rad,mu+rad
    # Minimize c f^2 - 2 s f over each interval; original inputs fixed.
    obj=lambda f:count*f*f-2*sum_y*f
    f=np.where(obj(lo)<=obj(hi),lo,hi)
    vertex=np.clip(np.divide(sum_y,count,out=np.zeros_like(sum_y),where=count!=0),lo,hi)
    f=np.where((count>0)&(obj(vertex)<obj(f)),vertex,f)
    f[fixed]=actual[fixed,0]
    delta=f-mu
    other_mean=mu-delta/(MEMBERS-1)
    off=np.sqrt(np.maximum(MEMBERS*var-MEMBERS*delta**2/(MEMBERS-1),0)/2)
    witness=np.repeat(other_mean[:,None],MEMBERS,axis=1);witness[:,0]=f
    witness[:,1]+=off;witness[:,2]-=off;witness[fixed]=actual[fixed]
    witness_mu_error=float(np.max(np.abs(witness.mean(axis=1)-mu)))
    witness_var_error=float(np.max(np.abs(witness.var(axis=1)-var)))
    assert witness_mu_error<1e-10 and witness_var_error<1e-10
    assert np.array_equal(witness[inverse[:n]], actual[inverse[:n]])
    sa,sb=np.split(inverse[n:],2)
    witness_contrast=((witness[sa]-t[:,None])**2).mean(axis=0)-((witness[sb]-t[:,None])**2).mean(axis=0)
    sharp_min=float(obj(f).sum()/n**2)
    assert abs(witness_contrast[0]-sharp_min)<1e-10
    result = dict(finite_query_sharp_min_member0=sharp_min,witness_contrasts=witness_contrast.tolist(),witness_mean_error=witness_mu_error,witness_variance_error=witness_var_error,unique_inputs=len(unique),fixed_inputs=int(fixed.sum()),summary_only_contrast_bounds=bounds, python=sys.version.split()[0], catboost=catboost.__version__, numpy=np.__version__, sklearn=sklearn.__version__, train=len(train),test=n, seed=SEED, members=MEMBERS, ordered_pairs=n*n, original_member_risk=original.tolist(), original_summary_risk=original_summary, original_numerical_errors=errors, features=rows, contrast=contrast.tolist(), positive_count=int((contrast>0).sum()), negative_count=int((contrast<0).sum()), contrast_mean=float(contrast.mean()), contrast_sd=float(contrast.std()), independent_pfi_sd=float(np.sqrt(sum(row['member_pfi_sd']**2 for row in rows))), contrast_min=float(contrast.min()), contrast_max=float(contrast.max()), data_sha256=hashlib.sha256(X.astype('<f8').tobytes()+ds.target.astype('<f8').tobytes()).hexdigest())
    print(json.dumps(result,indent=2))

if __name__ == '__main__':
    main()
