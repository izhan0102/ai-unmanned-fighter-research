"""Separate feature, parameter, membership and exact rank-metric checks; no fits."""
from pathlib import Path
from collections import Counter
from fractions import Fraction
import contextlib, hashlib, io, json, math, statistics, sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/external_qualification_deps'))
sys.path.insert(0,str(ROOT.parent/'.local_runtime/annotation_replay_deps'))
import pyulog
E=ROOT/'04_data/external_recording_execution_v1_0'
D=ROOT/'04_data/external_recording_design_v1_0'
O=ROOT/'06_experiments/results/external_recording_experiment_v1_0'
L=ROOT.parent/'.local_runtime/external_recording_experiment_v1_0'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def close(a,b):assert math.isclose(a,b,rel_tol=2e-11,abs_tol=2e-12),(a,b)
def quantile(values,p):
    s=sorted(values);at=(len(s)-1)*p;lo=math.floor(at);hi=math.ceil(at)
    return s[lo]+(at-lo)*(s[hi]-s[lo])
def metrics(rows):
    n=len(rows);positives=sum(r['label'] for r in rows);negatives=n-positives
    if not positives:return {'ap':None,'auc':None}
    ap=Fraction(0)
    for score in sorted({r['score'] for r in rows},reverse=True):
        block=[r for r in rows if r['score']==score]
        above=[r for r in rows if r['score']>=score]
        ap+=Fraction(sum(r['label'] for r in block),positives)*Fraction(sum(r['label'] for r in above),len(above))
    pos=[r['score'] for r in rows if r['label']==1];neg=[r['score'] for r in rows if r['label']==0]
    auc=Fraction(sum(2*(p>n)+(p==n) for p in pos for n in neg),2*positives*negatives) if negatives else None
    return {'ap':float(ap),'auc':float(auc) if auc is not None else None}

def main():
    frozen=read(O/'config_before_features.json')
    for name,digest in frozen['input_hashes'].items():assert sha(ROOT/name)==digest,name
    assert frozen['execution_script_sha256']==sha(ROOT/'06_experiments/run_external_recording_experiment_v1_0.py')
    assert frozen['parser_core_sha256']==sha(Path(pyulog.__file__).with_name('core.py'))
    source=read(D/'cohort_before_features.json');quality=read(E/'content_admission.json')
    features=read(E/'feature_records.json');admitted=features['records'];byid={r['identity']:r for r in admitted}
    assert len(features['feature_names'])==8 and len(byid)==len(admitted)
    assert {r['identity'] for r in quality if r['eligible']}==set(byid)
    assert {r['identity'] for r in quality}=={r['identity'] for r in source}
    max_feature_error=0.;joint=0;independent_quality={}
    for row in source:
        p=L/(row['sha256']+'.ulg');assert sha(p)==row['sha256'] and p.stat().st_size==row['bytes']
        try:
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):log=pyulog.ULog(str(p),message_name_filter_list=['sensor_combined'],disable_str_exceptions=False)
            sensor=next((d for d in log.data_list if d.name=='sensor_combined' and d.multi_id==0),None)
            fields=[f'{name}[{i}]' for name in ('gyro_rad','accelerometer_m_s2') for i in range(3)]
            if sensor is None or not all(f in sensor.data for f in fields+['timestamp']):independent_quality[row['identity']]=False;continue
            times=sensor.data['timestamp'];ordered=all(int(b)>int(a) for a,b in zip(times[:-1],times[1:]))
            vectors=[v for v in zip(*(sensor.data[f] for f in fields),strict=True) if all(math.isfinite(float(x)) for x in v)]
            okay=not log.file_corruption and ordered and len(vectors)>=256
            independent_quality[row['identity']]=okay
            if not okay:continue
            expected=[]
            for offset in (0,3):
                magnitudes=[math.sqrt(math.fsum(float(x)**2 for x in v[offset:offset+3])) for v in vectors]
                median=statistics.median(magnitudes);deviation=[abs(v-median) for v in magnitudes]
                expected.extend([median,quantile(magnitudes,.75)-quantile(magnitudes,.25),statistics.median(deviation),quantile(deviation,.95)])
            if not all(math.isfinite(x) for x in expected):independent_quality[row['identity']]=False;continue
            actual=byid[row['identity']]['features']
            for a,b in zip(expected,actual,strict=True):close(a,b);max_feature_error=max(max_feature_error,abs(a-b))
            joint+=len(vectors)
        except Exception as error:
            # A disagreement with an admitted record must never become an accepted exclusion.
            if row['identity'] in byid:raise
            independent_quality[row['identity']]=False
    assert {k for k,v in independent_quality.items() if v}==set(byid)
    result=read(O/'result.json');admission=read(O/'admission_before_fits.json')
    assert admission['all_passed'] and result['new_real_fits']==9
    preds=read(O/'predictions.json');savedmetrics=read(O/'fold_metrics.json')
    assert len(preds)==3*sum(r['label_state']=='labelled' for r in admitted)
    score_index={(r['fold'],r['arm'],r['identity']):r for r in preds};assert len(score_index)==len(preds)
    residuals=[];max_prediction_error=0.;mass_checks=[]
    for f in range(3):
        train=[r for r in admitted if r['label_state']=='labelled' and r['fold']!=f]
        test=[r for r in admitted if r['label_state']=='labelled' and r['fold']==f]
        unknown=[r for r in admitted if r['label_state']=='unannotated' and r['fold']!=f]
        assert not {r['group'] for r in test}&{r['group'] for r in train+unknown}
        assert not {d for r in test for d in r['dates']}&{d for r in train+unknown for d in r['dates']}
        assert not {r['identity'] for r in test}&{r['identity'] for r in train+unknown}
        n0=sum(r['label']==0 for r in train)
        masses={}
        for arm in ('Q','U','W'):
            saved=read(O/f'model_fold_{f}_{arm}.json');model=saved['parameters'];rows=train+unknown if arm=='U' else train
            assert saved['training_ids']==[r['identity'] for r in rows]
            expectedlabels=[r['label'] if r['label_state']=='labelled' else 0 for r in rows]
            assert saved['assigned_training_labels']==expectedlabels
            weights=[(n0+len(unknown))/n0 if arm=='W' and y==0 else 1. for y in expectedlabels]
            assert saved['training_weights']==weights
            for j in range(8):
                column=[r['features'][j] for r in train];mean=math.fsum(column)/len(column);scale=math.sqrt(math.fsum((v-mean)**2 for v in column)/len(column));scale=scale if scale>1e-12 else 1.
                close(model['medians'][j],statistics.median(column));close(model['means'][j],mean);close(model['scales'][j],scale)
            theta=[model['intercept']]+model['beta'];mass=math.fsum(weights)
            design=[[1.]+[(v-mu)/sd for v,mu,sd in zip(r['features'],model['means'],model['scales'],strict=True)] for r in rows]
            errors=[math.fsum(t*v for t,v in zip(theta,d,strict=True))-y for d,y in zip(design,expectedlabels,strict=True)]
            residual=max(abs(math.fsum(w*err*d[j] for w,err,d in zip(weights,errors,design,strict=True))/mass+(theta[j] if j else 0.)) for j in range(9))
            assert residual<1e-10;residuals.append(residual)
            objective=math.fsum(w*e*e for w,e in zip(weights,errors,strict=True))/(2*mass)+math.fsum(t*t for t in theta[1:])/2
            close(objective,model['objective']);close(mass,model['weight_mass'])
            positive_mass=math.fsum(w*y for w,y in zip(weights,expectedlabels,strict=True));close(positive_mass,model['positive_weight_mass'])
            masses[arm]=(mass,positive_mass)
            for r in test:
                d=[1.]+[(v-mu)/sd for v,mu,sd in zip(r['features'],model['means'],model['scales'],strict=True)]
                predicted=math.fsum(t*v for t,v in zip(theta,d,strict=True));stored=score_index[(f,arm,r['identity'])]
                assert stored['label']==r['label'] and stored['group']==r['group']
                close(predicted,stored['score']);max_prediction_error=max(max_prediction_error,abs(predicted-stored['score']))
            exact=metrics([r for r in preds if r['fold']==f and r['arm']==arm]);record=next(r for r in savedmetrics if r['fold']==f and r['arm']==arm)
            close(exact['ap'],record['ap']);close(exact['auc'],record['auc'])
        close(masses['U'][0],masses['W'][0]);close(masses['U'][1],masses['W'][1]);mass_checks.append({'fold':f,'U_and_W_mass':masses['U']})
    differences=[]
    for f in range(3):
        arms={a:metrics([r for r in preds if r['fold']==f and r['arm']==a]) for a in ('Q','U','W')}
        differences.append({metric+'_'+a+'_minus_'+b:arms[a][metric]-arms[b][metric] for metric in ('ap','auc') for a,b in [('U','W'),('U','Q'),('W','Q')]})
    for key,value in result['macro_differences'].items():close(value,math.fsum(r[key] for r in differences)/3)
    close(result['primary_endpoint'],math.fsum(r['ap_U_minus_W'] for r in differences)/3)
    deletions=read(O/'group_deletion_views.json');expected_groups={r['group'] for r in source if r['label_state']=='labelled'}
    assert len(deletions)==len(expected_groups) and {r['deleted_group'] for r in deletions}==expected_groups
    for deletion in deletions:
        changes=[]
        for f in range(3):
            u=[r for r in preds if r['fold']==f and r['arm']=='U' and r['group']!=deletion['deleted_group']]
            w=[r for r in preds if r['fold']==f and r['arm']=='W' and r['group']!=deletion['deleted_group']]
            if len({r['label'] for r in u})!=2:changes.append(None)
            else:changes.append(metrics(u)['ap']-metrics(w)['ap'])
        defined=all(v is not None for v in changes);assert deletion['defined']==defined
        for observed,expected in zip(deletion['fold_ap_U_minus_W'],changes,strict=True):
            if expected is None:assert observed is None
            else:close(observed,expected)
        if defined:close(deletion['mean_ap_U_minus_W'],math.fsum(changes)/3)
        else:assert deletion['mean_ap_U_minus_W'] is None
    benefit=all(r['ap_U_minus_W']>0 for r in differences) and all(r['defined'] and r['mean_ap_U_minus_W']>0 for r in deletions)
    harm=all(r['ap_U_minus_W']<0 for r in differences) and all(r['defined'] and r['mean_ap_U_minus_W']<0 for r in deletions)
    assert result['consistent_benefit']==benefit and result['consistent_harm']==harm
    for a in ('Q','U','W'):
        exact=metrics([r for r in preds if r['arm']==a])
        for metric in ('ap','auc'):close(exact[metric],result['pooled_metrics_secondary_descriptive'][a][metric])
    report={'date':'2026-12-04','all_passed':True,'new_fits_in_checker':0,'real_fits_verified':9,'raw_payloads_rehashed':len(source),'admitted_feature_vectors_recomputed':len(admitted),'finite_sensor_rows_used_for_independent_features':joint,'maximum_feature_absolute_difference':max_feature_error,'maximum_prediction_absolute_difference':max_prediction_error,'maximum_independent_normal_equation_residual':max(residuals),'class_mass_checks':mass_checks,'exact_fraction_AP_and_pairwise_AUC_agree':True,'all_group_deletion_views_verified':len(deletions),'input_and_execution_hashes_verified':True,'limitation':'Separate arithmetic and structural checks use the same pyulog raw format parser. This is not independent researcher replication or proof of physical labels.'}
    (ROOT/'07_logs/part_87_external_execution_checks.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
