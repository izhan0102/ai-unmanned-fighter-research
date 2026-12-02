"""Reconstruct preprocessing/predictions and independently recompute rank metrics."""
from pathlib import Path
from collections import defaultdict
import csv
import gzip
import hashlib
import itertools
import json
import math
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent / '.local_runtime/annotation_replay_deps'))
import numpy as np

OUT = ROOT / '06_experiments/results/alfa_paired_ridge_policy_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def independent_metrics(y, scores):
    positives=sum(y); negatives=len(y)-positives
    desc=sorted(zip(scores,y),key=lambda r:r[0],reverse=True)
    ap_terms=[]; seen=0; tp=0
    for score, block in itertools.groupby(desc,key=lambda r:r[0]):
        values=[v for _,v in block]; block_p=sum(values); seen+=len(values); tp+=block_p
        if positives:
            ap_terms.append((block_p/positives)*(tp/seen))
    ap=math.fsum(ap_terms) if positives else None
    below_negatives=0; concordance=0.0
    for score, block in itertools.groupby(sorted(zip(scores,y),key=lambda r:r[0]),key=lambda r:r[0]):
        values=[v for _,v in block]; p=sum(values); n=len(values)-p
        concordance+=p*(below_negatives+n/2); below_negatives+=n
    auc=concordance/(positives*negatives) if positives and negatives else None
    return ap,auc

def main():
    output=ROOT/'07_logs/part_52_paired_prediction_checks.json'; assert not output.exists()
    cfg=json.loads((OUT/'config_before_fits.json').read_text()); result=json.loads((OUT/'result.json').read_text())
    assert cfg['driver_sha256']==sha(ROOT/'06_experiments/run_alfa_paired_ridge_policy_v0_1.py')
    assert cfg['methods_sha256']==sha(ROOT/'06_experiments/offline_ridge_metrics_v0_1.py')
    assert cfg['protocol_sha256']==sha(ROOT/'00_admin/alfa_paired_ridge_policy_protocol_v0_1.md')
    exported=json.loads((ROOT/'04_data/alfa_paired_policy_features_v0_1/result.json').read_text())
    cache=ROOT.parent/exported['local_cache_path']; assert sha(cache)==cfg['cache_sha256']==exported['cache_sha256']
    data=np.load(cache,allow_pickle=False); x,y,t,f,session,unknown,keep=[data[k] for k in ['x','y','time','flight','session','unknown','boundary_keep']]
    evaluated=(~unknown)&keep; assert int(evaluated.sum())==46967 and not np.any(evaluated&unknown)
    by_key={}; by_session=defaultdict(list)
    with gzip.open(OUT/'paired_predictions.csv.gz','rt',encoding='utf-8',newline='') as stream:
        for row in csv.DictReader(stream):
            key=(row['flight'],int(row['timestamp_ns'])); assert key not in by_key
            by_key[key]=row; by_session[row['session']].append(row)
    assert len(by_key)==46967 and len(by_session)==12
    for index in np.flatnonzero(evaluated):
        case=exported['cases'][int(f[index])]; row=by_key[(case['flight'],int(t[index]))]
        assert int(row['source_label'])==int(y[index]) and row['session']==case['session']
    assert len(by_key)==int(evaluated.sum())
    fit_log=json.loads((OUT/'fit_log.json').read_text()); assert len(fit_log)==24
    membership=list(csv.DictReader((OUT/'fit_membership.csv').open(encoding='utf-8',newline='')))
    max_prediction_difference=0.0; max_normal_equation_residual=0.0
    for entry in fit_log:
        heldout=exported['session_keys'].index(entry['heldout_session'])
        test=evaluated&(session==heldout); train=evaluated&(session!=heldout)
        if entry['arm']=='include_assumed_zero':
            train=train|unknown
        assert int(train.sum())==entry['training_rows'] and int((train&unknown).sum())==entry['training_unknown_rows']
        assert not np.any(train&test) and int(test.sum())==entry['evaluation_rows']
        train_cases=set(int(i) for i in np.unique(f[train])); test_cases=set(int(i) for i in np.unique(f[test]))
        assert sorted(train_cases)==entry['training_case_indices'] and sorted(test_cases)==entry['evaluation_case_indices']
        assert not {exported['cases'][i]['raw_name_candidate'] for i in train_cases}&{exported['cases'][i]['raw_name_candidate'] for i in test_cases}
        model=np.load(ROOT/entry['model_path'],allow_pickle=False)
        raw=x[train]; med=np.array([float(np.median(column[np.isfinite(column)])) if np.any(np.isfinite(column)) else 0.0 for column in raw.T])
        filled=np.where(np.isfinite(raw),raw,med); mean=filled.mean(0); scale=filled.std(0);scale[scale<=1e-12]=1.0
        for expected,observed in [(med,model['medians']),(mean,model['means']),(scale,model['scales'])]:
            assert np.allclose(expected,observed,rtol=1e-12,atol=1e-12)
        intercept=float(y[train].mean());assert abs(intercept-float(model['intercept']))<1e-12
        z=(filled-mean)/scale
        residual=(z.T@z/len(z)+np.eye(52))@model['beta']-z.T@(y[train]-intercept)/len(z)
        residual_max=float(np.abs(residual).max());assert residual_max<1e-9
        max_normal_equation_residual=max(max_normal_equation_residual,residual_max)
        test_filled=np.where(np.isfinite(x[test]),x[test],med)
        replay=((test_filled-mean)/scale)@model['beta']+intercept
        score_name='quarantine_score' if entry['arm']=='quarantine' else 'include_assumed_zero_score'
        saved=np.array([float(by_key[(exported['cases'][int(f[i])]['flight'],int(t[i]))][score_name]) for i in np.flatnonzero(test)])
        difference=float(np.abs(replay-saved).max());max_prediction_difference=max(max_prediction_difference,difference)
        assert np.allclose(replay,saved,rtol=1e-9,atol=1e-9)
        records=[r for r in membership if r['fit_id']==entry['fit_id']];assert len(records)==47
        for row,case in zip(records,exported['cases'],strict=True):
            assert row['flight']==case['flight']
            assert int(row['training_rows'])==int((train&(f==case['flight_index'])).sum())
            assert int(row['evaluation_rows'])==int((test&(f==case['flight_index'])).sum())
    metrics=list(csv.DictReader((OUT/'session_metrics.csv').open(encoding='utf-8',newline='')))
    independently_paired=[]
    for name,records in sorted(by_session.items()):
        yy=[int(r['source_label']) for r in records]; values=[]
        for arm,score_name in [('quarantine','quarantine_score'),('include_assumed_zero','include_assumed_zero_score')]:
            scores=[float(r[score_name]) for r in records];ap,auc=independent_metrics(yy,scores)
            expected=next(r for r in metrics if r['heldout_session']==name and r['arm']==arm)
            assert abs(ap-float(expected['ap']))<1e-12 and abs(auc-float(expected['auc']))<1e-12
            assert int(expected['n'])==len(yy) and int(expected['positives'])==sum(yy)
            assert abs(float(expected['constant_score_ap'])-sum(yy)/len(yy))<1e-12
            values.append(ap)
        independently_paired.append(values[1]-values[0])
    delta=np.array(independently_paired);assert abs(float(delta.mean())-result['mean_paired_delta_ap_include_minus_quarantine'])<1e-12
    for arm in ['quarantine','include_assumed_zero']:
        observed=[float(r['ap']) for r in metrics if r['arm']==arm]
        assert abs(math.fsum(observed)/len(observed)-result['macro_session_ap'][arm])<1e-12
    all_records=list(by_key.values());yy=[int(r['source_label']) for r in all_records]
    for arm,key in [('quarantine','quarantine_score'),('include_assumed_zero','include_assumed_zero_score')]:
        ap,auc=independent_metrics(yy,[float(r[key]) for r in all_records])
        assert abs(ap-result['pooled_oof_secondary'][arm]['ap'])<1e-12 and abs(auc-result['pooled_oof_secondary'][arm]['auc'])<1e-12
    leave_one=[float(np.delete(delta,i).mean()) for i in range(len(delta))]
    assert np.allclose([min(leave_one),max(leave_one)],result['mean_delta_leave_one_proxy_out_range'],rtol=0,atol=1e-12)
    assert int((delta>1e-12).sum())==result['sessions_delta_positive'] and int((delta < -1e-12).sum())==result['sessions_delta_negative']
    report={'date':'2026-12-02','saved_paired_prediction_rows_verified':len(by_key),'source_labelled_evaluation_rows_identical':True,
            'fits_checked':len(fit_log),'membership_rows_checked':len(membership),'training_only_preprocessing_reconstructed':True,
            'no_heldout_session_or_raw_name_candidate_in_training':True,'max_linear_prediction_difference':max_prediction_difference,
            'max_normal_equation_residual':max_normal_equation_residual,'session_and_pooled_rank_metrics_independently_recomputed':True,
            'leave_one_proxy_summary_reproduced':True,'metric_tolerance':1e-12,'prediction_tolerance_abs_rel':1e-9,
            'scope':'Independent score/aggregation checks; same NumPy for linear algebra, separate standard-library rank metrics. No independent physical truth, published neural-model reproduction or population-generalisation claim.'}
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))

if __name__=='__main__':
    main()
