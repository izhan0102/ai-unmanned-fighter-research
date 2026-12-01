"""First frozen numerical-model fits on simulated civil-maintenance data."""
from pathlib import Path
import csv,hashlib,json,platform,time
import psutil
from rul_checkpoint_core_v0_1 import (ROOT,np,ARMS,load_training,features,fitting_rows,
    checkpoint_rows,fit_ridge,predict,conformal_radius,intervals,metrics)

OUT=ROOT/'06_experiments/results/rul_checkpoint_v0_1'


def main():
    if OUT.exists():raise RuntimeError('Refusing to overwrite prediction evidence')
    freeze=json.loads((ROOT/'00_admin/rul_checkpoint_freeze_v0_1.json').read_text())
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in freeze['sha256'].items())
    split=json.loads((ROOT/'04_data/rul_checkpoint_v0_1/split.json').read_text())
    assigned=[set(split[key]) for key in ['fit_units','calibration_units','validation_units']]
    assert [len(s) for s in assigned]==[60,20,20]
    assert not (assigned[0]&assigned[1] or assigned[0]&assigned[2] or assigned[1]&assigned[2])
    units,source_hash=load_training();assert set.union(*assigned)==set(units)
    OUT.mkdir()
    config={'date':'2026-12-01','scope':'Internal FD001 common-age feasibility check; not official test or novel-method evidence',
        'numerical_model_training':True,'qwen_training':False,'new_qwen_inference':False,'official_test_loaded':False,
        'source_train_member_sha256':source_hash,'split':split,'freeze':freeze,'numpy':np.__version__,
        'python':platform.python_version(),'platform':platform.platform(),'cpu_only':True,
        'blas_environment_threads':1,'ridge_alpha':1.,'nominal_miscoverage':.1,'checkpoint_cycle':100,
        'memory_limit':'Whole Python process peak working set if reported by OS; not isolated per-model memory or onboard hardware'}
    (OUT/'config_before_fit.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
    for name in freeze['sha256']:
        target=OUT/'source_snapshot'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/name).read_bytes())
    xfit,yfit,weight=fitting_rows(units,split['fit_units'])
    xcal,ycal=checkpoint_rows(units,split['calibration_units'])
    xval,yval=checkpoint_rows(units,split['validation_units'])
    allrows=[];result={};models={};start=time.perf_counter()
    for arm in ARMS:
        x,names=features(xfit,arm);calx,_=features(xcal,arm);valx,_=features(xval,arm)
        fit_start=time.perf_counter();model=fit_ridge(x,yfit,weight,names);fit_elapsed=time.perf_counter()-fit_start
        calpoint=predict(model,calx);radius,rank=conformal_radius(np.abs(ycal-calpoint))
        models[arm]={'model':model,'calibration_radius':radius,'calibration_rank':rank}
        point=predict(model,valx);lower,upper=intervals(point,radius)
        result[arm]={**metrics(yval,point,lower,upper),'fitted_predictor_count':len(names),
            'calibration_radius_cycles':radius,'calibration_rank':rank,'fit_elapsed_s':fit_elapsed}
        for role,ids,true,pred in [('calibration',split['calibration_units'],ycal,calpoint),
                                   ('validation',split['validation_units'],yval,point)]:
            lo,hi=intervals(pred,radius)
            for unit,y,p,l,h in zip(ids,true,pred,lo,hi):
                allrows.append({'arm':arm,'split':role,'unit':int(unit),'checkpoint_cycle':100,'true_rul_cycles':float(y),
                    'prediction_cycles':float(p),'signed_error_cycles':float(p-y),'lower_cycles':float(l),'upper_cycles':float(h),
                    'covered':bool(l<=y<=h)})
    memory=psutil.Process().memory_info()
    summary={'scope':config['scope'],'first_numerical_baseline_fit':True,'qwen_training':False,'official_test_loaded':False,
        'fit_engines':60,'fit_rows':len(xfit),'calibration_engines':20,'validation_engines':20,'models':result,
        'sensor_hypothesis_descriptively_supported':min(result[a]['rmse_cycles'] for a in ['sensors','age_sensors'])<result['age']['rmse_cycles'],
        'analysis_elapsed_s':time.perf_counter()-start,'whole_process_peak_working_set_bytes':getattr(memory,'peak_wset',None),
        'process_rss_after_analysis_bytes':memory.rss,'limit':'Single internal split, one checkpoint, simulated engines; no significance, safety, novelty or generalization guarantee'}
    (OUT/'fitted_models.json').write_text(json.dumps(models,indent=2,allow_nan=False),encoding='utf-8')
    with (OUT/'predictions.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(allrows[0]));writer.writeheader();writer.writerows(allrows)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False),encoding='utf-8')
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in freeze['sha256'].items())
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
