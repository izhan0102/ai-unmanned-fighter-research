"""Frozen offline family/date-key robustness; same-corpus development only."""
from pathlib import Path
import csv
import gzip
import hashlib
import json
import time
import offline_ridge_metrics_v0_1 as ridge
import offline_logistic_methods_v0_1 as logistic
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/alfa_family_date_robustness_v0_1'
ARMS=['quarantine','include_assumed_zero']
BLOCKS=[('logistic','session'),('ridge','date'),('logistic','date')]

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def index_sha(mask):return hashlib.sha256(np.flatnonzero(mask).astype('<i8').tobytes()).hexdigest()
def write_csv(path,rows):
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)

def main():
    assert not OUT.exists() and np.__version__=='2.2.6'
    export_path=ROOT/'04_data/alfa_paired_policy_features_v0_1/result.json'
    export=json.loads(export_path.read_text());cache=ROOT.parent/export['local_cache_path'];assert sha(cache)==export['cache_sha256']
    fixtures=ROOT/'07_logs/part_53_logistic_solver_fixtures.json';assert json.loads(fixtures.read_text())['passed']
    prior=ROOT/'06_experiments/results/alfa_paired_ridge_policy_v0_1'
    protocol=ROOT/'00_admin/alfa_family_date_robustness_protocol_v0_1.md'
    data=np.load(cache,allow_pickle=False)
    x,y,t,flight,session,unknown,keep=[data[k] for k in ['x','y','time','flight','session','unknown','boundary_keep']]
    known=(~unknown)&keep;assert int(known.sum())==46967
    session_keys=export['session_keys'];date_keys=sorted({s[:10] for s in session_keys})
    date=np.array([date_keys.index(session_keys[int(s)][:10]) for s in session],dtype=np.int16)
    assert len(set(date[known]))==5 and len(set(session[known]))==12
    OUT.mkdir(parents=True);(OUT/'models').mkdir()
    reference_paths=[prior/'result.json',prior/'paired_predictions.csv.gz',prior/'session_metrics.csv']
    config={'date':'2026-12-02','protocol_sha256':sha(protocol),'feature_cache_sha256':export['cache_sha256'],
        'export_metadata_sha256':sha(export_path),'driver_sha256':sha(Path(__file__)),
        'ridge_methods_sha256':sha(Path(ridge.__file__)),'logistic_methods_sha256':sha(Path(logistic.__file__)),
        'solver_fixture_sha256':sha(fixtures),'prior_reference_hashes':{str(p.relative_to(ROOT)):sha(p) for p in reference_paths},
        'new_blocks':BLOCKS,'planned_new_study_fits':44,'evaluation_rows':int(known.sum()),
        'primary_aggregation':'Same 12 original session-proxy AP units for every block',
        'same_corpus_outcomes_previously_inspected':True,'external_validation':False,'numpy':np.__version__}
    (OUT/'config_before_fits.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    predictions={};fit_log=[];membership=[];negative_controls=[];started=time.perf_counter()
    try:
        for family,grouping in BLOCKS:
            group=session if grouping=='session' else date
            keys=session_keys if grouping=='session' else date_keys
            matrix=np.full((len(y),2),np.nan)
            for heldout in sorted(int(i) for i in np.unique(group[known])):
                test=known&(group==heldout);base_train=known&(group!=heldout)
                unknown_allowed=unknown&(group!=heldout)
                pair_scores=[];pair_training_hashes=[]
                for arm_index,arm in enumerate(ARMS):
                    train=base_train if arm=='quarantine' else base_train|unknown_allowed
                    assert not np.any(train&test) and not np.any(train&(group==heldout)) and not np.any(test&unknown)
                    tr_cases=set(int(i) for i in np.unique(flight[train]));te_cases=set(int(i) for i in np.unique(flight[test]))
                    assert not {export['cases'][i]['raw_name_candidate'] for i in tr_cases}&{export['cases'][i]['raw_name_candidate'] for i in te_cases}
                    fit_id=f'{family}_{grouping}_{heldout:02}_{arm}'
                    if family=='ridge':model=ridge.fit_ridge(x[train],y[train]);trace=[]
                    else:model,trace=logistic.fit_logistic(x[train],y[train])
                    score=ridge.predict(x[test],model);assert np.isfinite(score).all();matrix[test,arm_index]=score
                    target=OUT/'models'/f'{fit_id}.npz';np.savez_compressed(target,**model)
                    fit_log.append({'fit_id':fit_id,'family':family,'grouping':grouping,'heldout_key':keys[heldout],
                        'arm':arm,'training_rows':int(train.sum()),'training_unknown_rows':int((train&unknown).sum()),
                        'evaluation_rows':int(test.sum()),'training_indices_sha256':index_sha(train),
                        'evaluation_indices_sha256':index_sha(test),'model_path':str(target.relative_to(ROOT)),
                        'training_case_indices':sorted(tr_cases),'evaluation_case_indices':sorted(te_cases),
                        'optimisation_trace':trace})
                    pair_scores.append(score);pair_training_hashes.append(index_sha(train))
                    for case in export['cases']:
                        ix=flight==case['flight_index']
                        membership.append({'fit_id':fit_id,'flight':case['flight'],'session':case['session'],
                            'date_key':case['session'][:10],'raw_name_candidate':case['raw_name_candidate'],
                            'training_rows':int((train&ix).sum()),'evaluation_rows':int((test&ix).sum())})
                if grouping=='date' and np.any(unknown&(group==heldout)):
                    difference=float(np.abs(pair_scores[0]-pair_scores[1]).max())
                    assert pair_training_hashes[0]==pair_training_hashes[1] and difference<=1e-12
                    negative_controls.append({'family':family,'heldout_date_key':keys[heldout],
                        'identical_training_indices':True,'max_prediction_difference':difference,
                        'evaluation_rows':int(test.sum()),'unknown_training_rows_both_arms':0})
                print(f'Completed {family}/{grouping}, held out {keys[heldout]}',flush=True)
            assert np.isfinite(matrix[known]).all() and np.isnan(matrix[~known]).all()
            predictions[(family,grouping)]=matrix
    except Exception as error:
        (OUT/'failed_run.json').write_text(json.dumps({'error':f'{type(error).__name__}: {error}',
            'completed_fit_log':fit_log,'scope':'First failed outcome preserved; no silent solver/parameter changes.'},indent=2)+'\n',encoding='utf-8')
        raise
    assert len(fit_log)==44 and len(negative_controls)==2
    write_csv(OUT/'fit_membership.csv',membership)
    (OUT/'fit_log.json').write_text(json.dumps(fit_log,indent=2)+'\n',encoding='utf-8')
    columns=[f'{family}_{grouping}_{arm}_score' for family,grouping in BLOCKS for arm in ARMS]
    with gzip.open(OUT/'new_paired_predictions.csv.gz','wt',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['flight','session','date_key','timestamp_ns','source_label']+columns)
        for index in np.flatnonzero(known):
            case=export['cases'][int(flight[index])]
            writer.writerow([case['flight'],case['session'],case['session'][:10],int(t[index]),int(y[index])]+
                [float(predictions[(family,grouping)][index,j]) for family,grouping in BLOCKS for j in range(2)])
    # Include the committed ridge/session reference without refitting or replacing it.
    previous=np.full((len(y),2),np.nan)
    mapping={(export['cases'][int(flight[i])]['flight'],int(t[i])):int(i) for i in np.flatnonzero(known)}
    with gzip.open(prior/'paired_predictions.csv.gz','rt',encoding='utf-8',newline='') as stream:
        for row in csv.DictReader(stream):
            index=mapping.pop((row['flight'],int(row['timestamp_ns'])))
            assert int(row['source_label'])==int(y[index])
            previous[index]=[float(row['quarantine_score']),float(row['include_assumed_zero_score'])]
    assert not mapping and np.isfinite(previous[known]).all()
    predictions[('ridge','session')]=previous
    metrics=[];paired=[];summaries=[];date_secondary=[]
    for (family,grouping),matrix in predictions.items():
        delta=[];aps=[[],[]]
        for heldout in sorted(int(i) for i in np.unique(session[known])):
            selected=known&(session==heldout);pair=[]
            for j,arm in enumerate(ARMS):
                m=ridge.rank_metrics(y[selected],matrix[selected,j]);pair.append(m)
                metrics.append({'family':family,'grouping':grouping,'session':session_keys[heldout],'arm':arm,**m})
            d=None if pair[0]['ap'] is None else pair[1]['ap']-pair[0]['ap']
            paired.append({'family':family,'grouping':grouping,'session':session_keys[heldout],
                'n':pair[0]['n'],'quarantine_ap':pair[0]['ap'],'include_assumed_zero_ap':pair[1]['ap'],
                'delta_ap_include_minus_quarantine':d,'quarantine_auc':pair[0]['auc'],'include_assumed_zero_auc':pair[1]['auc']})
            if d is not None:
                delta.append(d)
                for j in range(2):aps[j].append(pair[j]['ap'])
        d=np.array(delta);leave=[float(np.delete(d,i).mean()) for i in range(len(d))]
        summaries.append({'family':family,'grouping':grouping,'source':'frozen_prior_reference' if (family,grouping)==('ridge','session') else 'new_fits',
            'primary_eligible_session_units':len(d),'macro_session_ap_quarantine':float(np.mean(aps[0])),
            'macro_session_ap_include':float(np.mean(aps[1])),'mean_paired_delta_ap':float(d.mean()),
            'median_paired_delta_ap':float(np.median(d)),'positive':int((d>1e-12).sum()),'negative':int((d < -1e-12).sum()),
            'tied':int((np.abs(d)<=1e-12).sum()),'leave_one_session_mean_range':[min(leave),max(leave)],
            'pooled_secondary':{arm:ridge.rank_metrics(y[known],matrix[known,j]) for j,arm in enumerate(ARMS)}})
        if grouping=='date':
            for heldout in sorted(int(i) for i in np.unique(date[known])):
                selected=known&(date==heldout)
                for j,arm in enumerate(ARMS):
                    date_secondary.append({'family':family,'date_key':date_keys[heldout],'arm':arm,**ridge.rank_metrics(y[selected],matrix[selected,j])})
    write_csv(OUT/'session_metrics_common_aggregation.csv',metrics)
    write_csv(OUT/'paired_session_effects.csv',paired);write_csv(OUT/'date_aggregate_secondary.csv',date_secondary)
    result={'date':'2026-12-02','new_study_fits':len(fit_log),'reused_prior_study_fits':24,'synthetic_fixture_fits_separate':4,
        'evaluation_rows_common_to_all_blocks':int(known.sum()),'primary_aggregation_fixed_to_original_12_sessions':True,
        'elapsed_wall_seconds':time.perf_counter()-started,'comparisons':sorted(summaries,key=lambda r:(r['family'],r['grouping'])),
        'negative_controls':negative_controls,'external_confirmation_performed':False,
        'scope':'Same-corpus robustness with standard baselines. Filename-derived keys are not verified physical independence; no unknown-truth, novel-method, deployed-detector or fighter-capability claim.'}
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
