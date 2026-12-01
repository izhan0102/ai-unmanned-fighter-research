"""Execute frozen fitting/calibration allocation comparison without overwrite."""
import csv
import hashlib
import json
import platform
from rul_checkpoint_core_v0_1 import ROOT,np,load_training,checkpoint_rows,features,predict,conformal_radius,intervals,metrics
from rul_robustness_core_v0_1 import ARMS,fit_model

OUT=ROOT/'06_experiments/results/rul_allocation_v0_1'


def main():
    if OUT.exists():
        raise RuntimeError('Refusing to overwrite allocation results')
    freeze=json.loads((ROOT/'00_admin/rul_allocation_freeze_v0_1.json').read_text())
    for name,digest in freeze['sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    splits=json.loads((ROOT/'04_data/rul_allocation_v0_1/splits.json').read_text())['allocations']
    units,sha=load_training()
    OUT.mkdir(parents=True)
    config=dict(date='2026-12-01',freeze=freeze,numpy=np.__version__,python=platform.python_version(),
        source_sha256=sha,scope='Development comparison on known simulated FD001 engines; joint fitting/calibration allocation effect',
        qwen_training=False,official_test_values_loaded=False)
    (OUT/'config_before_fit.json').write_text(json.dumps(config,indent=2))
    for name in freeze['sha256']:
        target=OUT/'source_snapshot'/name;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes((ROOT/name).read_bytes())
    models={};records=[];predictions=[]
    for split in splits:
        seed,n=split['seed'],split['calibration_size'];key=f'{seed}_{n}';models[key]={}
        cr,yc=checkpoint_rows(units,split['calibration_units']);vr,yv=checkpoint_rows(units,split['validation_units'])
        for arm in ARMS:
            model,info=fit_model(units,split['fit_units'],arm)
            feature_arm='constant' if arm=='checkpoint_constant' else arm
            cx,_=features(cr,feature_arm);vx,_=features(vr,feature_arm)
            cp=predict(model,cx);vp=predict(model,vx)
            q,k=conformal_radius(np.abs(yc-cp));lo,hi=intervals(vp,q)
            models[key][arm]=dict(model=model,radius_cycles=q,rank=k,**info)
            records.append(dict(seed=seed,calibration_size=n,fit_engines=len(split['fit_units']),arm=arm,
                radius_cycles=q,rank=k,**metrics(yv,vp,lo,hi)))
            for role,ids,true,point in [('calibration',split['calibration_units'],yc,cp),('validation',split['validation_units'],yv,vp)]:
                low,high=intervals(point,q)
                for u,y,p,l,h in zip(ids,true,point,low,high):
                    predictions.append(dict(seed=seed,calibration_size=n,arm=arm,split=role,unit=u,
                        true_rul_cycles=float(y),prediction_cycles=float(p),lower_cycles=float(l),upper_cycles=float(h),covered=bool(l<=y<=h)))
    aggregates=[];paired=[]
    for arm in ARMS:
        for n in (20,40,60):
            selected=[r for r in records if r['arm']==arm and r['calibration_size']==n]
            aggregates.append(dict(arm=arm,calibration_size=n,fit_engines=80-n,
                mean_split_rmse_cycles=float(np.mean([r['rmse_cycles'] for r in selected])),
                mean_coverage=float(np.mean([r['empirical_coverage'] for r in selected])),
                minimum_coverage=min(r['empirical_coverage'] for r in selected),
                splits_below_nominal=sum(r['empirical_coverage']<.9 for r in selected),
                mean_interval_width_cycles=float(np.mean([r['average_interval_width_cycles'] for r in selected]))))
            if n==20:continue
            for r in selected:
                base=next(b for b in records if b['seed']==r['seed'] and b['arm']==arm and b['calibration_size']==20)
                paired.append(dict(seed=r['seed'],arm=arm,calibration_size=n,
                    delta_rmse_cycles=r['rmse_cycles']-base['rmse_cycles'],
                    delta_coverage=r['empirical_coverage']-base['empirical_coverage'],
                    delta_width_cycles=r['average_interval_width_cycles']-base['average_interval_width_cycles']))
    for name,rows in [('per_split_metrics.csv',records),('predictions.csv',predictions),('aggregates.csv',aggregates),('paired_deltas.csv',paired)]:
        with (OUT/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'fitted_models.json').write_text(json.dumps(models,indent=2,allow_nan=False))
    summary=dict(fits=len(records),prediction_rows=len(predictions),validation_units=87,
        validation_appearances_per_arm_per_allocation=200,independent_engine_count_not_600=True,
        aggregate=aggregates,limits='Joint allocation changes fit and calibration sets; overlapping known source units, no pure causal size effect, novelty, independent confirmation or aircraft transfer.')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    for name,digest in freeze['sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
