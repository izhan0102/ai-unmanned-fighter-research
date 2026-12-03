"""Execute the frozen public, unarmed UAV recording-level statistical comparison."""
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
import contextlib, hashlib, importlib.metadata, io, json, platform, sys, time

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/external_qualification_deps'))
sys.path.insert(0,str(ROOT.parent/'.local_runtime/annotation_replay_deps'))
import numpy as np
import pyulog
from offline_weighted_ridge_v0_1 import preprocessing, fit, predict
from offline_ridge_metrics_v0_1 import rank_metrics

D=ROOT/'04_data/external_recording_design_v1_0'
E=ROOT/'04_data/external_recording_execution_v1_0'
OUT=ROOT/'06_experiments/results/external_recording_experiment_v1_0'
LOCAL=ROOT.parent/'.local_runtime/external_recording_experiment_v1_0'
FIELDS=[f'{name}[{i}]' for name in ('gyro_rad','accelerometer_m_s2') for i in range(3)]
FEATURES=[f'{name}_{stat}' for name in ('gyro_magnitude','acceleration_magnitude') for stat in ('median','iqr','mad','p95_absolute_deviation')]

def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,value):p.write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def serial(model):return {k:v.tolist() if hasattr(v,'tolist') else v for k,v in model.items()}

def fixtures():
    cases=[('perfect',[1,1,0,0],[4,3,2,1],Fraction(1),Fraction(1)),('one_error',[1,0,1],[3,2,1],Fraction(5,6),Fraction(1,2)),('all_tied',[1,0,1],[1,1,1],Fraction(2,3),Fraction(1,2)),('tied_top',[1,0,1,0],[3,3,2,1],Fraction(7,12),Fraction(5,8))]
    for name,y,s,ap,auc in cases:
        observed=rank_metrics(y,s)
        assert abs(observed['ap']-float(ap))<1e-12 and abs(observed['auc']-float(auc))<1e-12,name
    prep={'medians':np.zeros(1),'means':np.zeros(1),'scales':np.ones(1)}
    intercept=fit(np.zeros((2,1)),[0,1],[1,3],prep)
    slope=fit(np.array([[-1.],[1.]]),[0,1],[1,1],prep)
    assert abs(float(intercept['intercept'])-.75)<1e-12 and abs(float(intercept['beta'][0]))<1e-12
    assert abs(float(intercept['objective'])-.09375)<1e-12
    assert abs(float(slope['intercept'])-.5)<1e-12 and abs(float(slope['beta'][0])-.25)<1e-12 and abs(float(slope['objective'])-.0625)<1e-12
    return {'rank_fixtures':len(cases),'synthetic_solver_fits':2,'all_passed':True,'real_fits_before_check':0,'expected_intercept_fixture':{'intercept':.75,'beta':0,'objective':.09375},'expected_slope_fixture':{'intercept':.5,'beta':.25,'objective':.0625}}

def main():
    started=time.perf_counter()
    assert not OUT.exists(), 'Preserve existing outcomes; no implicit refit'
    assert sys.version_info[:2]==(3,13) and np.__version__=='2.2.6' and importlib.metadata.version('pyulog')=='1.4.0'
    OUT.mkdir(parents=True)
    frozen=read(D/'config_before_cohort.json')
    for name,h in frozen['input_hashes'].items():assert sha(ROOT/name)==h,name
    cohort=read(D/'cohort_before_features.json');acq=read(E/'acquisition.json')
    assert acq['complete'] and acq['cohort_sha256']==sha(D/'cohort_before_features.json')
    assert len(acq['records'])==len(cohort)==113 and acq['total_bytes']==402457385
    config={'started_utc':datetime.now(timezone.utc).isoformat(),'python':platform.python_version(),'platform':platform.platform(),'numpy':np.__version__,'pyulog':importlib.metadata.version('pyulog'),'feature_names':FEATURES,'input_hashes':{str(p.relative_to(ROOT)):sha(p) for p in [D/'cohort_before_features.json',D/'config_before_cohort.json',E/'acquisition.json',ROOT/'00_admin/external_recording_experiment_protocol_v1_0.md',ROOT/'06_experiments/offline_weighted_ridge_v0_1.py',ROOT/'06_experiments/offline_ridge_metrics_v0_1.py',ROOT/'00_admin/acquire_external_recordings_v1_0.ps1']},'execution_script_sha256':sha(Path(__file__)),'parser_core_sha256':sha(Path(pyulog.__file__).with_name('core.py')),'predictive_outcomes_inspected_before_this_execution':False,'planned_real_fits':9,'predeclared_protocol_version':'1.0'}
    save(OUT/'config_before_features.json',config)
    save(OUT/'fixtures_before_real_fits.json',fixtures())
    qualities=[];eligible=[]
    for row in cohort:
        p=LOCAL/(row['sha256']+'.ulg')
        assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],'Abort: content mismatch'
        with p.open('rb') as stream:assert stream.read(7)==b'ULog\x01\x12\x35','Abort: wrong payload'
        quality={'identity':row['identity'],'label_state':row['label_state'],'label':row['label'],'fold':row['fold'],'group':row['group'],'bytes_verified':row['bytes'],'eligible':False}
        captured=io.StringIO()
        try:
            with contextlib.redirect_stdout(captured),contextlib.redirect_stderr(captured):
                log=pyulog.ULog(str(p),message_name_filter_list=['sensor_combined'],disable_str_exceptions=False)
            sensor=next((d for d in log.data_list if d.name=='sensor_combined' and d.multi_id==0),None)
            reasons=[]
            if log.file_corruption:reasons.append('parser_corruption_flag')
            if sensor is None or not all(f in sensor.data for f in FIELDS+['timestamp']):reasons.append('required_sensor_schema_missing')
            else:
                times=sensor.data['timestamp'];values=np.column_stack([sensor.data[f] for f in FIELDS]).astype(np.float64)
                finite=np.isfinite(values).all(axis=1);ordered=bool(np.all(times[1:]>times[:-1]))
                quality.update({'sensor_rows':len(times),'joint_finite_rows':int(finite.sum()),'strictly_increasing_timestamps':ordered})
                if not ordered:reasons.append('timestamps_not_strictly_increasing')
                if int(finite.sum())<256:reasons.append('fewer_than_256_joint_finite_rows')
                if not reasons:
                    values=values[finite];features=[]
                    for vector in (values[:,:3],values[:,3:]):
                        magnitude=np.linalg.norm(vector,axis=1);median=float(np.median(magnitude));deviation=abs(magnitude-median)
                        features.extend([median,float(np.quantile(magnitude,.75,method='linear')-np.quantile(magnitude,.25,method='linear')),float(np.median(deviation)),float(np.quantile(deviation,.95,method='linear'))])
                    if not np.isfinite(features).all():reasons.append('nonfinite_feature_vector')
                    else:eligible.append({**row,'features':features});quality['eligible']=True
            quality['exclusion_reasons']=reasons
        except Exception as error:
            quality.update({'parse_error':type(error).__name__+': '+str(error),'exclusion_reasons':['parse_or_content_processing_error']})
        quality['parser_diagnostics']=captured.getvalue()
        qualities.append(quality)
    save(E/'content_admission.json',qualities)
    save(E/'feature_records.json',{'feature_names':FEATURES,'records':eligible})
    folds=[]
    for f in range(3):
        test=[r for r in eligible if r['label_state']=='labelled' and r['fold']==f]
        train=[r for r in eligible if r['label_state']=='labelled' and r['fold']!=f]
        unknown=[r for r in eligible if r['label_state']=='unannotated' and r['fold']!=f]
        tc=Counter(r['label'] for r in test);trc=Counter(r['label'] for r in train)
        folds.append({'fold':f,'test_normal':tc[0],'test_anomaly':tc[1],'train_normal':trc[0],'train_anomaly':trc[1],'unknown_train':len(unknown),'admission_passed':tc[0]>=2 and tc[1]>=2 and trc[0]>0 and trc[1]>0 and len(unknown)>0,'test_ids':[r['identity'] for r in test],'labelled_train_ids':[r['identity'] for r in train],'unknown_train_ids':[r['identity'] for r in unknown]})
    save(OUT/'admission_before_fits.json',{'admitted':len(eligible),'excluded':len(cohort)-len(eligible),'folds':folds,'all_passed':all(r['admission_passed'] for r in folds),'real_fits_so_far':0})
    if not all(r['admission_passed'] for r in folds):
        result={'status':'STOPPED_CONTENT_ADMISSION_GATE','new_real_fits':0,'synthetic_fixture_fits':2,'folds':folds,'runtime_seconds':time.perf_counter()-started}
        save(OUT/'result.json',result);print(json.dumps(result,indent=2));return
    byid={r['identity']:r for r in eligible};predictions=[];metrics=[];models=[]
    for fold in folds:
        f=fold['fold'];train=[byid[i] for i in fold['labelled_train_ids']];test=[byid[i] for i in fold['test_ids']];unknown=[byid[i] for i in fold['unknown_train_ids']]
        assert not {r['group'] for r in test}&{r['group'] for r in train+unknown}
        x=np.array([r['features'] for r in train]);y=np.array([r['label'] for r in train]);xt=np.array([r['features'] for r in test]);yt=np.array([r['label'] for r in test]);prep=preprocessing(x)
        for arm in ('Q','U','W'):
            rows=train+unknown if arm=='U' else train
            xx=np.array([r['features'] for r in rows]);yy=np.array([r['label'] if r['label_state']=='labelled' else 0 for r in rows]);w=np.ones(len(rows))
            if arm=='W':w[yy==0]=(fold['train_normal']+len(unknown))/fold['train_normal']
            model=fit(xx,yy,w,prep);scores=predict(xt,model)
            assert np.isfinite(scores).all() and float(model['normal_equation_residual'])<1e-10
            models.append({'fold':f,'arm':arm,'parameters':serial(model),'training_ids':[r['identity'] for r in rows],'assigned_training_labels':yy.tolist(),'training_weights':w.tolist()})
            save(OUT/f'model_fold_{f}_{arm}.json',models[-1])
            metric={'fold':f,'arm':arm,**rank_metrics(yt,scores)};metrics.append(metric)
            for r,score in zip(test,scores,strict=True):predictions.append({'identity':r['identity'],'group':r['group'],'fold':f,'label':r['label'],'arm':arm,'score':float(score)})
    assert len(models)==9
    save(OUT/'predictions.json',predictions);save(OUT/'fold_metrics.json',metrics)
    differences=[]
    for f in range(3):
        m={r['arm']:r for r in metrics if r['fold']==f}
        differences.append({'fold':f,**{metric+'_'+a+'_minus_'+b:m[a][metric]-m[b][metric] for metric in ('ap','auc') for a,b in [('U','W'),('U','Q'),('W','Q')]}})
    groups=sorted({r['group'] for r in cohort if r['label_state']=='labelled'});deletions=[]
    for group in groups:
        changes=[]
        for f in range(3):
            arm_rows={a:[r for r in predictions if r['fold']==f and r['arm']==a and r['group']!=group] for a in ('U','W')}
            labels=[r['label'] for r in arm_rows['U']]
            if not labels or len(set(labels))!=2:changes.append(None)
            else:changes.append(rank_metrics(labels,[r['score'] for r in arm_rows['U']])['ap']-rank_metrics([r['label'] for r in arm_rows['W']],[r['score'] for r in arm_rows['W']])['ap'])
        deletions.append({'deleted_group':group,'fold_ap_U_minus_W':changes,'defined':all(v is not None for v in changes),'mean_ap_U_minus_W':float(np.mean(changes)) if all(v is not None for v in changes) else None})
    save(OUT/'group_deletion_views.json',deletions)
    means={k:float(np.mean([r[k] for r in differences])) for k in differences[0] if k!='fold'}
    signs=[r['ap_U_minus_W'] for r in differences]
    benefit=all(v>0 for v in signs) and all(r['defined'] and r['mean_ap_U_minus_W']>0 for r in deletions)
    harm=all(v<0 for v in signs) and all(r['defined'] and r['mean_ap_U_minus_W']<0 for r in deletions)
    pooled={}
    for a in ('Q','U','W'):
        rows=[r for r in predictions if r['arm']==a];pooled[a]=rank_metrics([r['label'] for r in rows],[r['score'] for r in rows])
    result={'date':'2026-12-04','status':'EXECUTED_PENDING_SEPARATE_CHECKS','selected':len(cohort),'admitted':len(eligible),'excluded':len(cohort)-len(eligible),'new_real_fits':9,'synthetic_fixture_fits':2,'primary_endpoint':means['ap_U_minus_W'],'macro_differences':means,'fold_differences':differences,'group_deletion_views':len(deletions),'undefined_deletion_views':sum(not r['defined'] for r in deletions),'consistent_benefit':benefit,'consistent_harm':harm,'direction':'consistent_benefit_descriptive' if benefit else 'consistent_harm_descriptive' if harm else 'mixed_or_unidentified','pooled_metrics_secondary_descriptive':pooled,'maximum_normal_equation_residual':max(r['parameters']['normal_equation_residual'] for r in models),'runtime_seconds':time.perf_counter()-started,'novelty_established':False,'physical_onset_replication':False,'scope':'Curated public unarmed UAV recording-level annotation-policy comparison; no aircraft control or deployment claim.'}
    save(OUT/'result.json',result);print(json.dumps(result,indent=2))

if __name__=='__main__':main()
