"""Paired, fixed offline ridge scores for a public civil-UAV data-policy study."""
from pathlib import Path
import csv
import gzip
import hashlib
import json
import time
import offline_ridge_metrics_v0_1 as methods
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '06_experiments/results/alfa_paired_ridge_policy_v0_1'
ARMS = ['quarantine', 'include_assumed_zero']

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)

def main():
    assert np.__version__ == '2.2.6' and not OUT.exists()
    export_path = ROOT / '04_data/alfa_paired_policy_features_v0_1/result.json'
    export = json.loads(export_path.read_text(encoding='utf-8'))
    cache = ROOT.parent / export['local_cache_path']; assert sha(cache) == export['cache_sha256']
    gate = ROOT / '04_data/alfa_annotation_value_gate_v0_1/result.json'; assert json.loads(gate.read_text())['passed']
    fixtures = ROOT / '07_logs/part_52_rank_metric_fixtures.json'; assert json.loads(fixtures.read_text())['all_passed']
    data = np.load(cache, allow_pickle=False)
    x,y,t,flight,session,unknown,keep = [data[k] for k in ['x','y','time','flight','session','unknown','boundary_keep']]
    known = ~unknown; evaluated = known & keep
    heldouts = sorted(int(s) for s in np.unique(session[known]))
    assert len(heldouts)==12 and int(evaluated.sum())==46967 and int(unknown.sum())==2054
    OUT.mkdir(parents=True); (OUT/'models').mkdir()
    protocol = ROOT / '00_admin/alfa_paired_ridge_policy_protocol_v0_1.md'
    config = {'date':'2026-12-02','protocol_sha256':sha(protocol),'export_metadata_sha256':sha(export_path),
              'cache_sha256':export['cache_sha256'],'label_gate_sha256':sha(gate),'metric_fixture_sha256':sha(fixtures),
              'driver_sha256':sha(Path(__file__)),'methods_sha256':sha(Path(methods.__file__)),
              'numpy':np.__version__,'lambda_mean_loss':1.0,'features':export['features'],'arms':ARMS,
              'heldout_session_indices':heldouts,'planned_fits':24,'evaluation_rows':int(evaluated.sum()),
              'primary_endpoint':'Mean paired within-proxy AP difference: include_assumed_zero minus quarantine',
              'preprocessing':'Training-only finite medians, means and population standard deviations; fixed schema',
              'not_a_reproduction_of_published_neural_model':True,'no_threshold_or_hyperparameter_selection':True}
    (OUT/'config_before_fits.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    predictions = np.full((len(y),2),np.nan); metrics=[]; membership=[]; fit_log=[]
    started=time.perf_counter()
    for heldout in heldouts:
        test = evaluated & (session==heldout)
        base_train = evaluated & (session!=heldout)
        assert test.any() and base_train.any()
        for arm_index,arm in enumerate(ARMS):
            train = base_train if arm=='quarantine' else base_train | unknown
            assert not np.any(train & test) and not np.any(unknown & test)
            train_cases=set(int(i) for i in np.unique(flight[train])); test_cases=set(int(i) for i in np.unique(flight[test]))
            train_sources={export['cases'][i]['raw_name_candidate'] for i in train_cases}
            test_sources={export['cases'][i]['raw_name_candidate'] for i in test_cases}
            assert not train_sources & test_sources
            assert set(int(i) for i in np.unique(session[train])).isdisjoint({heldout})
            fit_id=f'session_{heldout:02}_{arm}'
            model=methods.fit_ridge(x[train],y[train])
            score=methods.predict(x[test],model); assert np.isfinite(score).all()
            predictions[test,arm_index]=score
            np.savez_compressed(OUT/'models'/f'{fit_id}.npz',**model)
            metric=methods.rank_metrics(y[test],score)
            metrics.append({'heldout_session_index':heldout,'heldout_session':export['session_keys'][heldout],'arm':arm,**metric})
            fit_log.append({'fit_id':fit_id,'heldout_session':export['session_keys'][heldout],'arm':arm,
                'training_rows':int(train.sum()),'training_positive_rows':int(y[train].sum()),
                'training_unknown_rows':int((train&unknown).sum()),'evaluation_rows':int(test.sum()),
                'training_case_indices':sorted(train_cases),'evaluation_case_indices':sorted(test_cases),
                'raw_name_candidate_overlap':False,'normal_equation_residual_max':float(model['normal_equation_residual_max']),
                'model_path':str((OUT/'models'/f'{fit_id}.npz').relative_to(ROOT))})
            for case in export['cases']:
                index=case['flight_index']; count_train=int((train&(flight==index)).sum()); count_test=int((test&(flight==index)).sum())
                membership.append({'fit_id':fit_id,'arm':arm,'heldout_session':export['session_keys'][heldout],
                    'flight':case['flight'],'source_session':case['session'],'raw_name_candidate':case['raw_name_candidate'],
                    'training_rows':count_train,'evaluation_rows':count_test,
                    'role':'train' if count_train else 'evaluation' if count_test else 'excluded'})
        print(f"Completed paired held-out proxy {export['session_keys'][heldout]}",flush=True)
    assert np.isfinite(predictions[evaluated]).all() and np.isnan(predictions[~evaluated]).all()
    write_csv(OUT/'session_metrics.csv',metrics); write_csv(OUT/'fit_membership.csv',membership)
    with gzip.open(OUT/'paired_predictions.csv.gz','wt',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['flight','session','timestamp_ns','source_label','quarantine_score','include_assumed_zero_score'])
        for index in np.flatnonzero(evaluated):
            case=export['cases'][int(flight[index])]
            writer.writerow([case['flight'],case['session'],int(t[index]),int(y[index]),float(predictions[index,0]),float(predictions[index,1])])
    paired=[]
    for heldout in heldouts:
        a,b=[next(r for r in metrics if r['heldout_session_index']==heldout and r['arm']==arm) for arm in ARMS]
        paired.append({'session':a['heldout_session'],'n':a['n'],'positives':a['positives'],'constant_ap':a['constant_score_ap'],
                       'quarantine_ap':a['ap'],'include_assumed_zero_ap':b['ap'],
                       'delta_ap_include_minus_quarantine':None if a['ap'] is None else b['ap']-a['ap'],
                       'quarantine_auc':a['auc'],'include_assumed_zero_auc':b['auc'],
                       'delta_auc_include_minus_quarantine':None if a['auc'] is None else b['auc']-a['auc']})
    write_csv(OUT/'paired_session_differences.csv',paired)
    eligible=[r for r in paired if r['delta_ap_include_minus_quarantine'] is not None]
    delta=np.array([r['delta_ap_include_minus_quarantine'] for r in eligible]); assert len(delta)>1
    leave_one=np.array([np.delete(delta,i).mean() for i in range(len(delta))])
    pooled={arm:methods.rank_metrics(y[evaluated],predictions[evaluated,i]) for i,arm in enumerate(ARMS)}
    result={'date':'2026-12-02','completed_fits':len(fit_log),'elapsed_wall_seconds':time.perf_counter()-started,
        'evaluated_sessions':len(heldouts),'sessions_with_defined_ap':len(eligible),'same_evaluation_rows_both_arms':int(evaluated.sum()),
        'macro_session_ap':{arm:float(np.mean([r[f'{"quarantine" if arm=="quarantine" else "include_assumed_zero"}_ap'] for r in eligible])) for arm in ARMS},
        'macro_constant_score_ap':float(np.mean([r['constant_ap'] for r in eligible])),
        'mean_paired_delta_ap_include_minus_quarantine':float(delta.mean()),'median_paired_delta_ap':float(np.median(delta)),
        'sessions_delta_positive':int((delta>1e-12).sum()),'sessions_delta_negative':int((delta < -1e-12).sum()),'sessions_delta_tied':int((np.abs(delta)<=1e-12).sum()),
        'paired_delta_ap_range':[float(delta.min()),float(delta.max())],
        'mean_delta_leave_one_proxy_out_range':[float(leave_one.min()),float(leave_one.max())],
        'pooled_oof_secondary':pooled,'pooled_warning':'Scores come from different fits; within-proxy macro AP is primary.',
        'no_confidence_interval_or_significance_claim':True,
        'scope':'Fixed offline ridge sensitivity on one civil-UAV corpus. Not a federated/neural-model reproduction, online detector, physical ground-truth validation, novel method or fighter capability.'}
    (OUT/'fit_log.json').write_text(json.dumps(fit_log,indent=2)+'\n',encoding='utf-8')
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
