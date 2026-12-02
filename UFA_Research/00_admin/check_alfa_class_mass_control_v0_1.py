"""Independent gradients, scores, memberships and ranking calculations; no refits."""
from pathlib import Path
from collections import defaultdict
import csv,gzip,hashlib,json,math,sys
from check_alfa_paired_ridge_policy_v0_1 import independent_metrics
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent/'.local_runtime/annotation_replay_deps'))
import numpy as np
OUT=ROOT/'06_experiments/results/alfa_class_mass_control_v0_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ish(m):return hashlib.sha256(np.flatnonzero(m).astype('<i8').tobytes()).hexdigest()
def read_csv(p):
    with p.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def main():
    cfg=json.loads((OUT/'config_before_fits.json').read_text(encoding='utf-8'));result=json.loads((OUT/'result.json').read_text(encoding='utf-8'))
    for key,path in [('protocol_sha256','00_admin/alfa_class_mass_control_protocol_v0_1.md'),('driver_sha256','06_experiments/run_alfa_class_mass_control_v0_1.py'),('methods_sha256','06_experiments/offline_weighted_ridge_v0_1.py'),('fixture_sha256','07_logs/part_66_weighted_solver_fixtures.json')]:assert sha(ROOT/path)==cfg[key]
    meta=json.loads((ROOT/'04_data/alfa_paired_policy_features_v0_1/result.json').read_text(encoding='utf-8'));cache=ROOT.parent/meta['local_cache_path'];assert sha(cache)==cfg['feature_cache_sha256']
    a=np.load(cache,allow_pickle=False);x,y,t,f,s,u,k=[a[v] for v in ['x','y','time','flight','session','unknown','boundary_keep']];known=(~u)&k;ix=np.flatnonzero(known);assert len(ix)==46967
    with gzip.open(OUT/'predictions.csv.gz','rt',encoding='utf-8',newline='') as stream:rows=list(csv.DictReader(stream))
    assert len(rows)==len(ix);scores=np.full((len(y),3),np.nan)
    for i,row in zip(ix,rows,strict=True):
        assert row['flight']==meta['cases'][int(f[i])]['flight'] and row['session']==meta['session_keys'][int(s[i])] and int(row['timestamp_ns'])==int(t[i]) and int(row['source_label'])==int(y[i]);scores[i]=[float(row[arm+'_score']) for arm in ['Q','U','W']]
    log=json.loads((OUT/'fit_log.json').read_text(encoding='utf-8'));members=read_csv(OUT/'fit_membership.csv');assert len(log)==36 and len(members)==1692
    max_gradient=max_score=0.;stats_by_session={}
    for entry in log:
        sid=meta['session_keys'].index(entry['heldout_session']);base=known&(s!=sid);test=known&(s==sid);train=base|(u&(s!=sid)) if entry['arm']=='U' else base
        assert ish(base)==entry['preprocessing_indices_sha256'] and ish(train)==entry['training_indices_sha256'] and ish(test)==entry['evaluation_indices_sha256'] and not np.any(train&test)
        n0=int((y[base]==0).sum());m=int((u&(s!=sid)).sum());w=np.ones(int(train.sum()));negative_weight=(n0+m)/n0 if entry['arm']=='W' else 1.
        if entry['arm']=='W':w[y[train]==0]=negative_weight
        assert abs(negative_weight-entry['negative_weight'])<1e-12 and entry['training_rows']==int(train.sum()) and entry['training_unknown_rows']==int((train&u).sum())
        model=np.load(ROOT/entry['model_path'],allow_pickle=False);raw=x[base];med=np.array([float(np.median(c[np.isfinite(c)])) if np.isfinite(c).any() else 0. for c in raw.T]);filled=np.where(np.isfinite(raw),raw,med);mean=filled.mean(0);scale=filled.std(0);scale[scale<=1e-12]=1.
        for name,value in [('medians',med),('means',mean),('scales',scale)]:assert np.allclose(value,model[name],rtol=1e-12,atol=1e-12)
        if sid in stats_by_session:
            for name,value in stats_by_session[sid].items():assert np.array_equal(value,model[name])
        else:stats_by_session[sid]={name:model[name].copy() for name in ['medians','means','scales']}
        z=(np.where(np.isfinite(x[train]),x[train],med)-mean)/scale;b=model['beta'];intercept=float(model['intercept']);err=z@b+intercept-y[train];mass=float(w.sum());gradient=np.r_[float(np.sum(w*err)/mass),z.T@(w*err)/mass+b]
        gradient_max=float(abs(gradient).max());max_gradient=max(max_gradient,gradient_max);assert gradient_max<1e-9
        assert abs(mass-float(model['weight_mass']))<1e-8 and abs(float(w@y[train])-float(model['positive_weight_mass']))<1e-9 and float(model['lambda'])==1.
        objective=float(np.sum(w*err**2)/(2*mass)+.5*(b@b));assert abs(objective-float(model['objective']))<1e-12
        predicted=((np.where(np.isfinite(x[test]),x[test],med)-mean)/scale)@b+intercept;j=['Q','U','W'].index(entry['arm']);saved=scores[test,j];diff=float(abs(predicted-saved).max());max_score=max(max_score,diff);assert np.allclose(predicted,saved,rtol=1e-9,atol=1e-9)
        tr=set(np.unique(f[train]).tolist());te=set(np.unique(f[test]).tolist());assert sorted(tr)==entry['training_case_indices'] and sorted(te)==entry['evaluation_case_indices'] and not {meta['cases'][i]['raw_name_candidate'] for i in tr}&{meta['cases'][i]['raw_name_candidate'] for i in te}
        records=[r for r in members if r['fit_id']==entry['fit_id']];assert len(records)==47
        for row,case in zip(records,meta['cases'],strict=True):
            mask=f==case['flight_index'];assert row['flight']==case['flight'] and [int(row[v]) for v in ['training_rows','evaluation_rows','preprocessing_rows']]==[int((train&mask).sum()),int((test&mask).sum()),int((base&mask).sum())]
    metrics=read_csv(OUT/'session_metrics.csv');paired=read_csv(OUT/'paired_effects.csv');assert len(metrics)==36 and len(paired)==12
    aps=defaultdict(list);deltas=defaultdict(list)
    for sid in sorted(set(s[known])):
        sel=known&(s==sid);current=[]
        for j,arm in enumerate(['Q','U','W']):
            ap,auc=independent_metrics(y[sel].tolist(),scores[sel,j].tolist());row=next(r for r in metrics if r['session']==meta['session_keys'][int(sid)] and r['arm']==arm)
            assert abs(ap-float(row['ap']))<1e-12 and abs(auc-float(row['auc']))<1e-12 and int(row['n'])==int(sel.sum()) and int(row['positives'])==int(y[sel].sum());aps[arm].append(ap);current.append(ap)
        record=next(r for r in paired if r['session']==meta['session_keys'][int(sid)])
        for name,i,j in [('U_minus_W_ap',1,2),('U_minus_Q_ap',1,0),('W_minus_Q_ap',2,0)]:value=current[i]-current[j];assert abs(value-float(record[name]))<1e-12;deltas[name].append(value)
    for arm,values in aps.items():assert abs(math.fsum(values)/12-result['macro_session_ap'][arm])<1e-12
    for name,values in deltas.items():
        r=result['comparisons'][name];mean=math.fsum(values)/12;leave=[(math.fsum(values)-v)/11 for v in values];assert abs(mean-r['mean'])<1e-12 and abs(float(np.median(values))-r['median'])<1e-12 and np.allclose([min(leave),max(leave)],r['leave_one_session_mean_range'],atol=1e-12,rtol=0)
        assert [sum(v>1e-12 for v in values),sum(v < -1e-12 for v in values),sum(abs(v)<=1e-12 for v in values)]==[r[v] for v in ['positive','negative','tied']]
    for j,arm in enumerate(['Q','U','W']):
        ap,auc=independent_metrics(y[known].tolist(),scores[known,j].tolist());assert abs(ap-result['pooled_secondary'][arm]['ap'])<1e-12 and abs(auc-result['pooled_secondary'][arm]['auc'])<1e-12
    prior=ROOT/'06_experiments/results/alfa_paired_ridge_policy_v0_1/paired_predictions.csv.gz'
    with gzip.open(prior,'rt',encoding='utf-8',newline='') as stream:old=list(csv.DictReader(stream))
    assert len(old)==len(rows)
    for before,now in zip(old,rows,strict=True):assert (before['flight'],before['timestamp_ns'])==(now['flight'],now['timestamp_ns'])
    qdifference=max(abs(float(a['quarantine_score'])-float(b['Q_score'])) for a,b in zip(old,rows,strict=True));assert qdifference<1e-9
    report={'passed':True,'models_reconstructed_without_refitting':36,'prediction_rows':46967,'membership_rows_checked':1692,'session_metric_rows_checked':36,'pooled_metric_sets_checked':3,'max_prediction_difference':max_score,'max_objective_gradient_infinity_norm':max_gradient,'common_preprocessing_identical_across_arms':True,'max_Q_prediction_difference_from_previous_solver':qdifference,'rank_metrics_separately_implemented':True,'scope':'Independent calculations in one workspace; no external personnel, untouched data or physical label verification.'}
    (ROOT/'07_logs/part_67_class_mass_control_checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
