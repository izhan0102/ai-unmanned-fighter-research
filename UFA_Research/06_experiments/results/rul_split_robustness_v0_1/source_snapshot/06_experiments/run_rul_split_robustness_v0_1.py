"""Frozen repeated internal engine partitions; preserve each seed and every arm."""
from collections import Counter
import csv,hashlib,json,platform,time
from pathlib import Path
import psutil
from rul_checkpoint_core_v0_1 import ROOT,np,load_training,checkpoint_rows,features,predict,conformal_radius,intervals,metrics
from rul_robustness_core_v0_1 import ARMS,SEEDS,fit_model,aggregate

OUT=ROOT/'06_experiments/results/rul_split_robustness_v0_1'


def main():
    if OUT.exists():raise RuntimeError('Refusing to overwrite robustness evidence')
    freeze=json.loads((ROOT/'00_admin/rul_split_robustness_freeze_v0_1.json').read_text())
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in freeze['sha256'].items())
    prior=json.loads((ROOT/'00_admin/rul_checkpoint_freeze_v0_1.json').read_text())
    core='06_experiments/rul_checkpoint_core_v0_1.py'
    assert hashlib.sha256((ROOT/core).read_bytes()).hexdigest()==prior['sha256'][core]
    manifest=json.loads((ROOT/'04_data/rul_split_robustness_v0_1/splits.json').read_text())
    splits=manifest['splits'];assert [s['seed'] for s in splits]==SEEDS
    units,source_hash=load_training()
    for split in splits:
        groups=[set(split[k]) for k in ['fit_units','calibration_units','validation_units']]
        assert [len(g) for g in groups]==[60,20,20] and len(set.union(*groups))==100
    OUT.mkdir()
    config={'date':'2026-12-01','scope':'Repeated internal splits of the same 100 simulated FD001 training engines',
        'frozen_before_fit':freeze,'split_manifest':manifest,'source_member_sha256':source_hash,'numpy':np.__version__,
        'python':platform.python_version(),'platform':platform.platform(),'numeric_predictors_fitted':50,
        'qwen_training':False,'official_test_values_loaded':False,'primary_core_unchanged':True,
        'timer_boundary':'All split fitting/calibration/validation loops; excludes source loading, startup, serialization and graphing',
        'memory_boundary':'Whole Python process OS peak working set when available; not per-model or airborne memory'}
    (OUT/'config_before_fit.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
    for name in freeze['sha256']:
        target=OUT/'source_snapshot'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/name).read_bytes())
    models={};per_split=[];predictions=[];start=time.perf_counter()
    for split in splits:
        seed=split['seed'];models[str(seed)]={}
        calibration,ycal=checkpoint_rows(units,split['calibration_units'])
        validation,yval=checkpoint_rows(units,split['validation_units'])
        for arm in ARMS:
            fit_start=time.perf_counter();model,info=fit_model(units,split['fit_units'],arm)
            fit_elapsed=time.perf_counter()-fit_start
            feature_arm='constant' if arm=='checkpoint_constant' else arm
            cx,_=features(calibration,feature_arm);vx,_=features(validation,feature_arm)
            cp=predict(model,cx);q,rank=conformal_radius(np.abs(ycal-cp));assert rank==19 and np.isfinite(q)
            vp=predict(model,vx);lo,hi=intervals(vp,q)
            models[str(seed)][arm]={'model':model,'radius_cycles':q,'rank':rank,**info}
            per_split.append({'seed':seed,'arm':arm,**metrics(yval,vp,lo,hi),**info,
                'calibration_radius_cycles':q,'calibration_mean_true_rul':float(ycal.mean()),
                'validation_mean_true_rul':float(yval.mean()),'fit_elapsed_s':fit_elapsed})
            for role,ids,true,point in [('calibration',split['calibration_units'],ycal,cp),('validation',split['validation_units'],yval,vp)]:
                low,high=intervals(point,q)
                for unit,y,p,l,h in zip(ids,true,point,low,high):
                    predictions.append({'seed':seed,'arm':arm,'split':role,'unit':int(unit),'checkpoint_cycle':100,
                        'true_rul_cycles':float(y),'prediction_cycles':float(p),'signed_error_cycles':float(p-y),
                        'lower_cycles':float(l),'upper_cycles':float(h),'covered':bool(l<=y<=h)})
    elapsed=time.perf_counter()-start
    paired=[]
    for seed in SEEDS:
        records={r['arm']:r for r in per_split if r['seed']==seed}
        for arm in ['sensors','age_sensors']:
            for baseline in ['age','constant','checkpoint_constant']:
                paired.append({'seed':seed,'arm':arm,'baseline':baseline,
                    'delta_rmse_cycles':records[arm]['rmse_cycles']-records[baseline]['rmse_cycles']})
    contrasts={}
    for arm in ['sensors','age_sensors']:
        contrasts[arm]={}
        for baseline in ['age','constant','checkpoint_constant']:
            values=np.array([r['delta_rmse_cycles'] for r in paired if r['arm']==arm and r['baseline']==baseline])
            contrasts[arm][baseline]={'splits':len(values),'rmse_wins':int(np.sum(values < -1e-12)),
                'rmse_losses':int(np.sum(values > 1e-12)),'numerical_ties':int(np.sum(np.abs(values)<=1e-12)),
                'mean_paired_delta_cycles':float(values.mean()),'median_paired_delta_cycles':float(np.median(values)),
                'minimum_paired_delta_cycles':float(values.min()),'maximum_paired_delta_cycles':float(values.max())}
    exposure=Counter(u for split in splits for u in split['validation_units'])
    memory=psutil.Process().memory_info()
    summary={'scope':config['scope'],'seeds':SEEDS,'fitted_predictors':50,'unique_source_engines':100,
        'validation_appearances_per_arm':200,'unique_validation_engines':len(exposure),
        'validation_appearance_counts':dict(sorted(exposure.items())),
        'aggregate':aggregate(per_split),'paired_rmse_contrasts':contrasts,'analysis_elapsed_s':elapsed,
        'whole_process_peak_working_set_bytes':getattr(memory,'peak_wset',None),
        'qwen_training':False,'official_test_values_loaded':False,
        'limits':'Repeated observations of the same known source fleet; no independent-200-engine sample, population CI, significance, novelty or aircraft guarantee'}
    for name,rows in [('per_split_metrics.csv',per_split),('predictions.csv',predictions),('paired_rmse.csv',paired)]:
        with (OUT/name).open('w',newline='',encoding='utf-8') as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    (OUT/'fitted_models.json').write_text(json.dumps(models,indent=2,allow_nan=False),encoding='utf-8')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False),encoding='utf-8')
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in freeze['sha256'].items())
    print(json.dumps({'fitted_predictors':50,'unique_validation_engines':len(exposure),
        'mean_split_rmse':{a:summary['aggregate'][a]['rmse_cycles']['mean_of_splits'] for a in ARMS},
        'coverage_ranges':{a:summary['aggregate'][a]['empirical_coverage'] for a in ARMS},'paired_rmse_contrasts':contrasts},indent=2))


if __name__=='__main__':main()
