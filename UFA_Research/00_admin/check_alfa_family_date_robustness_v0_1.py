"""Independent reconstruction, without fitting, of the frozen robustness run."""
from pathlib import Path
import csv, gzip, hashlib, json, math, sys
from check_alfa_paired_ridge_policy_v0_1 import independent_metrics
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/annotation_replay_deps'))
import numpy as np
OUT=ROOT/'06_experiments/results/alfa_family_date_robustness_v0_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ish(m):return hashlib.sha256(np.flatnonzero(m).astype('<i8').tobytes()).hexdigest()
def rows(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def main():
    cfg=json.loads((OUT/'config_before_fits.json').read_text())
    for key,path in [('driver_sha256','06_experiments/run_alfa_family_date_robustness_v0_1.py'),('ridge_methods_sha256','06_experiments/offline_ridge_metrics_v0_1.py'),('logistic_methods_sha256','06_experiments/offline_logistic_methods_v0_1.py'),('protocol_sha256','00_admin/alfa_family_date_robustness_protocol_v0_1.md'),('solver_fixture_sha256','07_logs/part_53_logistic_solver_fixtures.json')]:assert sha(ROOT/path)==cfg[key]
    for path,h in cfg['prior_reference_hashes'].items():assert sha(ROOT/path)==h
    meta=json.loads((ROOT/'04_data/alfa_paired_policy_features_v0_1/result.json').read_text())
    cache=ROOT.parent/meta['local_cache_path'];assert sha(cache)==cfg['feature_cache_sha256']
    a=np.load(cache,allow_pickle=False);x,y,t,f,s,u,k=[a[z] for z in ['x','y','time','flight','session','unknown','boundary_keep']]
    known=(~u)&k;keys=meta['session_keys'];days=sorted({v[:10] for v in keys});d=np.array([days.index(keys[int(v)][:10]) for v in s])
    indices=np.flatnonzero(known);assert len(indices)==46967
    matrices={}
    for path,blocks in [(OUT/'new_paired_predictions.csv.gz',[('logistic','session'),('ridge','date'),('logistic','date')]),(ROOT/'06_experiments/results/alfa_paired_ridge_policy_v0_1/paired_predictions.csv.gz',[('ridge','session')])]:
        with gzip.open(path,'rt',encoding='utf-8',newline='') as stream:rr=list(csv.DictReader(stream))
        assert len(rr)==len(indices)
        for i,row in zip(indices,rr,strict=True):
            assert row['flight']==meta['cases'][int(f[i])]['flight'] and int(row['timestamp_ns'])==int(t[i]) and int(row['source_label'])==int(y[i])
        for family,grouping in blocks:
            m=np.full((len(y),2),np.nan)
            for j,arm in enumerate(['quarantine','include_assumed_zero']):
                col=f'{family}_{grouping}_{arm}_score' if path.parent==OUT else f'{arm}_score'
                m[known,j]=[float(r[col]) for r in rr]
            matrices[family,grouping]=m
    logs=json.loads((OUT/'fit_log.json').read_text());membership=rows(OUT/'fit_membership.csv');assert len(logs)==44 and len(membership)==2068
    max_score=max_ridge=max_grad=0.;controls=[]
    for log in logs:
        group=s if log['grouping']=='session' else d;gkeys=keys if log['grouping']=='session' else days;held=gkeys.index(log['heldout_key'])
        test=known&(group==held);train=known&(group!=held)
        if log['arm']=='include_assumed_zero':train|=u&(group!=held)
        assert ish(train)==log['training_indices_sha256'] and ish(test)==log['evaluation_indices_sha256']
        assert int(train.sum())==log['training_rows'] and int((train&u).sum())==log['training_unknown_rows'] and int(test.sum())==log['evaluation_rows']
        assert not np.any(train&test) and not np.any(train&(group==held))
        tc=set(np.unique(f[train]).tolist());ec=set(np.unique(f[test]).tolist())
        assert sorted(tc)==log['training_case_indices'] and sorted(ec)==log['evaluation_case_indices']
        assert not {meta['cases'][i]['raw_name_candidate'] for i in tc}&{meta['cases'][i]['raw_name_candidate'] for i in ec}
        model=np.load(ROOT/log['model_path'],allow_pickle=False);raw=x[train]
        med=np.array([np.median(v[np.isfinite(v)]) if np.isfinite(v).any() else 0. for v in raw.T]);filled=np.where(np.isfinite(raw),raw,med);mean=filled.mean(0);scale=filled.std(0);scale[scale<=1e-12]=1.
        for aa,bb in [(med,model['medians']),(mean,model['means']),(scale,model['scales'])]:assert np.allclose(aa,bb,rtol=1e-12,atol=1e-12)
        z=(filled-mean)/scale;b=model['beta'];intercept=float(model['intercept']);assert float(model['lambda'])==1 and int(model['training_rows'])==len(z)
        if log['family']=='ridge':
            assert abs(intercept-y[train].mean())<1e-12
            residual=(z.T@z/len(z)+np.eye(52))@b-z.T@(y[train]-intercept)/len(z);r=float(abs(residual).max());assert r<1e-9;max_ridge=max(max_ridge,r)
        else:
            logits=z@b+intercept;p=np.exp(-np.logaddexp(0.,-logits));err=p-y[train]
            grad=np.r_[err.mean(),z.T@err/len(z)+b];r=float(abs(grad).max());assert r<=1e-8;max_grad=max(max_grad,r)
            objective=float(np.mean(np.logaddexp(0.,logits)-y[train]*logits)+.5*(b@b));assert abs(objective-float(model['objective']))<1e-12
            trace=log['optimisation_trace'];assert all(b['objective']<=a['objective']+1e-14 for a,b in zip(trace,trace[1:]))
        replay=((np.where(np.isfinite(x[test]),x[test],med)-mean)/scale)@b+intercept
        j=0 if log['arm']=='quarantine' else 1;saved=matrices[log['family'],log['grouping']][test,j];difference=float(abs(replay-saved).max());max_score=max(max_score,difference);assert np.allclose(replay,saved,rtol=1e-9,atol=1e-9)
        members=[r for r in membership if r['fit_id']==log['fit_id']];assert len(members)==47
        for row,case in zip(members,meta['cases'],strict=True):
            assert row['flight']==case['flight'] and int(row['training_rows'])==int((train&(f==case['flight_index'])).sum()) and int(row['evaluation_rows'])==int((test&(f==case['flight_index'])).sum())
    metricrows=rows(OUT/'session_metrics_common_aggregation.csv');assert len(metricrows)==96
    result=json.loads((OUT/'result.json').read_text());paired=rows(OUT/'paired_session_effects.csv');secondary=rows(OUT/'date_aggregate_secondary.csv');assert len(paired)==48 and len(secondary)==20
    for (family,grouping),m in matrices.items():
        aps=[[],[]];delta=[]
        for session in sorted(set(s[known])):
            sel=known&(s==session)
            for j,arm in enumerate(['quarantine','include_assumed_zero']):
                ap,auc=independent_metrics(y[sel].tolist(),m[sel,j].tolist());r=next(r for r in metricrows if (r['family'],r['grouping'],r['session'],r['arm'])==(family,grouping,keys[int(session)],arm))
                assert abs(ap-float(r['ap']))<1e-12 and abs(auc-float(r['auc']))<1e-12 and int(r['n'])==int(sel.sum()) and int(r['positives'])==int(y[sel].sum());aps[j].append(ap)
            delta.append(aps[1][-1]-aps[0][-1]);pr=next(r for r in paired if (r['family'],r['grouping'],r['session'])==(family,grouping,keys[int(session)]));assert abs(delta[-1]-float(pr['delta_ap_include_minus_quarantine']))<1e-12
        summary=next(r for r in result['comparisons'] if (r['family'],r['grouping'])==(family,grouping));mean=math.fsum(delta)/12
        assert abs(mean-summary['mean_paired_delta_ap'])<1e-12 and abs(float(np.median(delta))-summary['median_paired_delta_ap'])<1e-12
        for j,arm in enumerate(['quarantine','include_assumed_zero']):
            assert abs(math.fsum(aps[j])/12-summary['macro_session_ap_quarantine' if j==0 else 'macro_session_ap_include'])<1e-12
            ap,auc=independent_metrics(y[known].tolist(),m[known,j].tolist());assert abs(ap-summary['pooled_secondary'][arm]['ap'])<1e-12 and abs(auc-summary['pooled_secondary'][arm]['auc'])<1e-12
        leave=[(math.fsum(delta)-v)/11 for v in delta];assert np.allclose([min(leave),max(leave)],summary['leave_one_session_mean_range'],rtol=0,atol=1e-12)
        for field,count in [('positive',sum(v>1e-12 for v in delta)),('negative',sum(v < -1e-12 for v in delta)),('tied',sum(abs(v)<=1e-12 for v in delta))]:assert summary[field]==count
        if grouping=='date':
            for day in sorted(set(d[known])):
                sel=known&(d==day)
                for j,arm in enumerate(['quarantine','include_assumed_zero']):
                    ap,auc=independent_metrics(y[sel].tolist(),m[sel,j].tolist());r=next(r for r in secondary if (r['family'],r['date_key'],r['arm'])==(family,days[int(day)],arm));assert abs(ap-float(r['ap']))<1e-12 and abs(auc-float(r['auc']))<1e-12
            sel=known&(d==days.index('2018-07-18'));diff=float(abs(m[sel,0]-m[sel,1]).max());assert diff==0.;controls.append({'family':family,'max_prediction_difference':diff})
    report={'passed':True,'new_models_reconstructed_without_refitting':44,'prediction_rows':46967,'primary_metric_rows_checked':96,'secondary_metric_rows_checked':20,'membership_rows_checked':2068,'max_prediction_difference':max_score,'max_ridge_normal_equation_residual':max_ridge,'max_logistic_gradient_infinity_norm':max_grad,'negative_controls':controls,'prior_reference_hashes_unchanged':True,'metric_checker_shared_with_part_52':True,'scope':'Independent calculations in the same workspace, not independent personnel or external validation.'}
    (ROOT/'07_logs/part_54_robustness_checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
