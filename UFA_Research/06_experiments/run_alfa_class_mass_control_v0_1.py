"""Execute the already specified three-arm offline diagnostic without tuning."""
from pathlib import Path
import csv,gzip,hashlib,json,time
import offline_weighted_ridge_v0_1 as methods
from offline_ridge_metrics_v0_1 import rank_metrics
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'06_experiments/results/alfa_class_mass_control_v0_1';ARMS=['Q','U','W']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def ish(mask):return hashlib.sha256(np.flatnonzero(mask).astype('<i8').tobytes()).hexdigest()
def csv_write(name,rows):
    with (OUT/name).open('w',encoding='utf-8',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def main():
    assert not OUT.exists() and np.__version__=='2.2.6'
    meta_path=ROOT/'04_data/alfa_paired_policy_features_v0_1/result.json';meta=json.loads(meta_path.read_text(encoding='utf-8'));cache=ROOT.parent/meta['local_cache_path'];assert sha(cache)==meta['cache_sha256']
    fixture=ROOT/'07_logs/part_66_weighted_solver_fixtures.json';assert json.loads(fixture.read_text(encoding='utf-8'))['passed']
    protocol=ROOT/'00_admin/alfa_class_mass_control_protocol_v0_1.md';OUT.mkdir();(OUT/'models').mkdir()
    config={'date':'2026-12-02','planned_fits':36,'fixture_fits_separate':5,'protocol_sha256':sha(protocol),'driver_sha256':sha(Path(__file__)),'methods_sha256':sha(Path(methods.__file__)),'fixture_sha256':sha(fixture),'feature_cache_sha256':sha(cache),'metadata_sha256':sha(meta_path),'preprocessing':'Quarantine training only, identical across all three arms','primary':'Per-original-session AP(U)-AP(W)','same_corpus_previously_inspected':True,'external_validation':False}
    (OUT/'config_before_fits.json').write_text(json.dumps(config,indent=2)+'\n')
    a=np.load(cache,allow_pickle=False);x,y,t,f,s,u,k=[a[v] for v in ['x','y','time','flight','session','unknown','boundary_keep']];known=(~u)&k;assert int(known.sum())==46967 and int(u.sum())==2054
    scores=np.full((len(y),3),np.nan);fits=[];membership=[];metrics=[];paired=[];start=time.perf_counter()
    try:
        for sid in sorted(int(v) for v in np.unique(s[known])):
            test=known&(s==sid);base=known&(s!=sid);unknown=u&(s!=sid);assert int(unknown.sum())==2054
            prep=methods.preprocessing(x[base]);n0=int((y[base]==0).sum());n1=int(y[base].sum());m=int(unknown.sum());summary=[]
            for j,arm in enumerate(ARMS):
                train=base|unknown if arm=='U' else base;weights=np.ones(int(train.sum()))
                negative_weight=(n0+m)/n0 if arm=='W' else 1.
                if arm=='W':weights[y[train]==0]=negative_weight
                assert not np.any(train&test) and not np.any(train&(s==sid))
                tr=set(np.unique(f[train]).tolist());te=set(np.unique(f[test]).tolist());assert not {meta['cases'][i]['raw_name_candidate'] for i in tr}&{meta['cases'][i]['raw_name_candidate'] for i in te}
                model=methods.fit(x[train],y[train],weights,prep);pred=methods.predict(x[test],model);assert np.isfinite(pred).all();scores[test,j]=pred
                if arm in {'U','W'}:assert np.isclose(float(model['weight_mass']),n0+n1+m,rtol=1e-12) and abs(float(model['positive_weight_mass'])-n1)<1e-9
                fit_id=f'session_{sid:02}_{arm}';path=OUT/'models'/f'{fit_id}.npz';np.savez_compressed(path,**model)
                fits.append({'fit_id':fit_id,'heldout_session':meta['session_keys'][sid],'arm':arm,'training_rows':int(train.sum()),'training_unknown_rows':int((train&u).sum()),'negative_weight':negative_weight,'weight_mass':float(weights.sum()),'positive_weight_mass':float(weights@y[train]),'training_indices_sha256':ish(train),'evaluation_indices_sha256':ish(test),'preprocessing_indices_sha256':ish(base),'model_path':str(path.relative_to(ROOT)),'training_case_indices':sorted(tr),'evaluation_case_indices':sorted(te)})
                for case in meta['cases']:
                    ix=f==case['flight_index'];membership.append({'fit_id':fit_id,'flight':case['flight'],'training_rows':int((train&ix).sum()),'evaluation_rows':int((test&ix).sum()),'preprocessing_rows':int((base&ix).sum())})
                metric=rank_metrics(y[test],pred);metrics.append({'session':meta['session_keys'][sid],'arm':arm,**metric});summary.append(metric)
            paired.append({'session':meta['session_keys'][sid],'Q_ap':summary[0]['ap'],'U_ap':summary[1]['ap'],'W_ap':summary[2]['ap'],'U_minus_W_ap':summary[1]['ap']-summary[2]['ap'],'U_minus_Q_ap':summary[1]['ap']-summary[0]['ap'],'W_minus_Q_ap':summary[2]['ap']-summary[0]['ap']})
            print('Completed '+meta['session_keys'][sid],flush=True)
    except Exception as error:
        (OUT/'failed_run.json').write_text(json.dumps({'error':f'{type(error).__name__}: {error}','completed_fits':fits},indent=2)+'\n');raise
    assert len(fits)==36 and np.isfinite(scores[known]).all() and np.isnan(scores[~known]).all()
    (OUT/'fit_log.json').write_text(json.dumps(fits,indent=2)+'\n');csv_write('fit_membership.csv',membership);csv_write('session_metrics.csv',metrics);csv_write('paired_effects.csv',paired)
    with gzip.open(OUT/'predictions.csv.gz','wt',encoding='utf-8',newline='') as stream:
        w=csv.writer(stream);w.writerow(['flight','session','timestamp_ns','source_label','Q_score','U_score','W_score'])
        for i in np.flatnonzero(known):w.writerow([meta['cases'][int(f[i])]['flight'],meta['session_keys'][int(s[i])],int(t[i]),int(y[i]),*scores[i]])
    comparisons={}
    for name in ['U_minus_W_ap','U_minus_Q_ap','W_minus_Q_ap']:
        d=np.array([r[name] for r in paired]);leave=[float(np.delete(d,i).mean()) for i in range(12)]
        comparisons[name]={'mean':float(d.mean()),'median':float(np.median(d)),'positive':int((d>1e-12).sum()),'negative':int((d < -1e-12).sum()),'tied':int((abs(d)<=1e-12).sum()),'leave_one_session_mean_range':[min(leave),max(leave)],'min_session':paired[int(d.argmin())]['session'],'min_effect':float(d.min()),'max_session':paired[int(d.argmax())]['session'],'max_effect':float(d.max())}
    result={'date':'2026-12-02','study_fits':36,'fixture_fits_separate':5,'evaluation_rows':int(known.sum()),'macro_session_ap':{arm:float(np.mean([r['ap'] for r in metrics if r['arm']==arm])) for arm in ARMS},'comparisons':comparisons,'pooled_secondary':{arm:rank_metrics(y[known],scores[known,j]) for j,arm in enumerate(ARMS)},'elapsed_seconds':time.perf_counter()-start,'novelty_established':False,'external_validation':False,'scope':'Adaptive same-corpus diagnostic with common quarantine preprocessing and a standard weighted ridge control. No true unknown label, independent physical flights or universal policy superiority established.'}
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
