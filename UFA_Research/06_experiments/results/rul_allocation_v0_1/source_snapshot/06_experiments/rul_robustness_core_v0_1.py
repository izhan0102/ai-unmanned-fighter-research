"""Standard comparator fits and descriptive split aggregation; no new estimator."""
from rul_checkpoint_core_v0_1 import np,features,fitting_rows,checkpoint_rows,fit_ridge

SEEDS=list(range(20261202,20261212))
ARMS=['constant','age','sensors','age_sensors','checkpoint_constant']


def make_split(unit_ids,seed):
    if len(unit_ids)!=100 or len(set(unit_ids))!=100:raise ValueError('Expected 100 unique units')
    ordered=np.random.Generator(np.random.PCG64(seed)).permutation(sorted(unit_ids))
    return {'seed':seed,'fit_units':sorted(map(int,ordered[:60])),
        'calibration_units':sorted(map(int,ordered[60:80])),'validation_units':sorted(map(int,ordered[80:]))}


def fit_model(units,fit_ids,arm):
    if arm=='checkpoint_constant':
        data,target=checkpoint_rows(units,fit_ids)
        x,names=features(data,'constant');weights=np.ones(len(target))
    else:
        data,target,weights=fitting_rows(units,fit_ids)
        x,names=features(data,arm)
    model=fit_ridge(x,target,weights,names)
    return model,{'fit_rows':len(data),'fitting_rule':'one cycle-100 row per fit unit' if arm=='checkpoint_constant' else 'all fit cycles; engine balanced'}


def aggregate(per_split):
    result={}
    for arm in ARMS:
        rows=[r for r in per_split if r['arm']==arm]
        if not rows:raise ValueError('Missing arm')
        output={'splits':len(rows),'validation_appearances':sum(r['engines'] for r in rows)}
        for key in ['rmse_cycles','mae_cycles','bias_cycles','empirical_coverage','average_interval_width_cycles']:
            values=np.array([r[key] for r in rows],dtype=float)
            output[key]={'mean_of_splits':float(values.mean()),'median_of_splits':float(np.median(values)),
                'minimum_split':float(values.min()),'maximum_split':float(values.max())}
        output['splits_below_nominal_coverage']=sum(r['empirical_coverage']<.9 for r in rows)
        result[arm]=output
    return result
