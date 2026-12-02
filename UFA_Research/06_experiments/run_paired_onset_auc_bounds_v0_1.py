"""Frozen-score onset-ambiguity evaluation; no aircraft control or model fitting."""
from pathlib import Path
from fractions import Fraction
import csv,gzip,hashlib,json,time
import offline_weighted_ridge_v0_1 as predict_methods
from offline_ridge_metrics_v0_1 import rank_metrics
import paired_onset_auc_bounds_v0_1 as solver
import numpy as np
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not OUT.exists();fixtures=ROOT/'07_logs/part_71_exact_bound_fixtures.json';fixture=json.loads(fixtures.read_text(encoding='utf-8'));assert fixture['passed'] and fixture['method_sha256']==sha(Path(solver.__file__))
    metapath=ROOT/'04_data/alfa_paired_policy_features_v0_1/result.json';meta=json.loads(metapath.read_text(encoding='utf-8'));cache=ROOT.parent/meta['local_cache_path'];assert sha(cache)==meta['cache_sha256']
    source=ROOT/'06_experiments/results/alfa_class_mass_control_v0_1';fits=json.loads((source/'fit_log.json').read_text(encoding='utf-8'));protocol=ROOT/'00_admin/paired_onset_auc_protocol_v0_1.md'
    OUT.mkdir();modelpaths=[ROOT/r['model_path'] for r in fits if r['arm'] in {'U','W'}]
    config={'date':'2026-12-02','protocol_sha256':sha(protocol),'solver_sha256':sha(Path(solver.__file__)),'runner_sha256':sha(Path(__file__)),'fixtures_sha256':sha(fixtures),'cache_sha256':sha(cache),'metadata_sha256':sha(metapath),'frozen_fit_log_sha256':sha(source/'fit_log.json'),'models':{str(p.relative_to(ROOT)):sha(p) for p in modelpaths},'new_model_fits':0,'scope':'Hypothetical symmetric 0.2-second onset contract; not calibrated physical uncertainty. Primary paired within-session AUC difference.'}
    (OUT/'config_before_predictions.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    a=np.load(cache,allow_pickle=False);x,y,t,f,s,u,keep=[a[v] for v in ['x','y','time','flight','session','unknown','boundary_keep']];known=~u;assert int(known.sum())==47111 and int((known&~keep).sum())==144
    score=np.full((len(y),2),np.nan);session_results=[];table=[];groups_archive=[];started=time.perf_counter()
    for sid in sorted(int(v) for v in np.unique(s[known])):
        mask=known&(s==sid);globalix=np.flatnonzero(mask);labels=y[mask].astype(int).tolist();fixed=list(labels);groups=[];groupnames=[];grouprecords=[]
        for caseindex in sorted(int(v) for v in np.unique(f[mask])):
            selected=[j for j,i in enumerate(globalix) if int(f[i])==caseindex and not keep[i]]
            if selected:
                assert len(selected)==len(set(selected)) and np.all(np.diff(t[globalix[selected]])>0)
                original=[labels[j] for j in selected];assert original==sorted(original)
                groups.append(selected);groupnames.append(meta['cases'][caseindex]['flight'])
                for j in selected:fixed[j]=0
                grouprecords.append({'flight':meta['cases'][caseindex]['flight'],'session_local_indices':selected,'cache_indices':[int(globalix[j]) for j in selected],'timestamps_ns':[int(t[globalix[j]]) for j in selected]})
        arrays=[]
        for j,arm in enumerate(['U','W']):
            entry=next(r for r in fits if r['heldout_session']==meta['session_keys'][sid] and r['arm']==arm);model=np.load(ROOT/entry['model_path'],allow_pickle=False);values=predict_methods.predict(x[mask],model);assert np.isfinite(values).all();arrays.append(values.tolist());score[mask,j]=values
        before=time.perf_counter();paired=solver.bounds(*arrays,fixed,groups);ma=solver.bounds(*arrays,fixed,groups,'a');mb=solver.bounds(*arrays,fixed,groups,'b');elapsed=time.perf_counter()-before
        independent_lower=Fraction(ma['lower_exact'])-Fraction(mb['upper_exact']);independent_upper=Fraction(ma['upper_exact'])-Fraction(mb['lower_exact']);assert independent_lower<=Fraction(paired['lower_exact'])<=Fraction(paired['upper_exact'])<=independent_upper
        ref=[rank_metrics(labels,v)['auc'] for v in arrays];nominal=ref[0]-ref[1];assert paired['lower']-1e-12<=nominal<=paired['upper']+1e-12
        corners=[]
        for choices in [[0]*len(groups),[len(g) for g in groups]]:
            lab=solver.witness(fixed,groups,choices);corners.append(rank_metrics(lab,arrays[0])['auc']-rank_metrics(lab,arrays[1])['auc'])
        record={'session':meta['session_keys'][sid],'n':len(labels),'reference_positive_count':sum(labels),'reference_auc_U':ref[0],'reference_auc_W':ref[1],'reference_difference':nominal,'boundary_groups':groupnames,'paired':paired,'marginal_U':ma,'marginal_W':mb,'independent_subtraction_lower':float(independent_lower),'independent_subtraction_upper':float(independent_upper),'two_global_corner_differences':corners,'bound_computation_seconds':elapsed};session_results.append(record)
        groups_archive.append({'session':meta['session_keys'][sid],'groups':grouprecords})
        table.append({'session':record['session'],'n':len(labels),'uncertain_rows':paired['uncertain_rows'],'event_bands':len(groups),'reference_auc_difference':nominal,'paired_lower':paired['lower'],'paired_upper':paired['upper'],'independent_lower':float(independent_lower),'independent_upper':float(independent_upper),'two_corner_lower':min(corners),'two_corner_upper':max(corners),'certified_sign_under_contract':'U higher' if paired['lower']>0 else 'W higher' if paired['upper']<0 else 'not identified','dp_transitions':paired['dp_transitions']})
        print('Solved '+record['session'],flush=True)
    assert np.isfinite(score[known]).all() and np.isnan(score[~known]).all()
    with gzip.open(OUT/'score_inputs.csv.gz','wt',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['cache_index','flight','session','timestamp_ns','source_label','ambiguous_boundary','U_score','W_score'])
        for i in np.flatnonzero(known):writer.writerow([int(i),meta['cases'][int(f[i])]['flight'],meta['session_keys'][int(s[i])],int(t[i]),int(y[i]),not bool(keep[i]),*score[i]])
    (OUT/'session_bound_details.json').write_text(json.dumps(session_results,indent=2)+'\n',encoding='utf-8');(OUT/'allowed_bands.json').write_text(json.dumps(groups_archive,indent=2)+'\n',encoding='utf-8')
    with (OUT/'session_bounds.csv').open('w',encoding='utf-8',newline='') as stream:writer=csv.DictWriter(stream,fieldnames=list(table[0]));writer.writeheader();writer.writerows(table)
    lo=sum((Fraction(r['paired']['lower_exact']) for r in session_results),Fraction())/12;hi=sum((Fraction(r['paired']['upper_exact']) for r in session_results),Fraction())/12
    marginal_lo=sum((Fraction(r['marginal_U']['lower_exact'])-Fraction(r['marginal_W']['upper_exact']) for r in session_results),Fraction())/12;marginal_hi=sum((Fraction(r['marginal_U']['upper_exact'])-Fraction(r['marginal_W']['lower_exact']) for r in session_results),Fraction())/12
    result={'date':'2026-12-02','evaluated_rows':47111,'uncertain_rows':144,'event_bands':sum(len(r['boundary_groups']) for r in session_results),'sessions':12,'new_model_fits':0,'primary_macro_reference_difference':sum(r['reference_difference'] for r in session_results)/12,'primary_macro_paired_interval':[float(lo),float(hi)],'primary_macro_paired_exact':[str(lo),str(hi)],'independent_marginal_subtraction_macro_interval':[float(marginal_lo),float(marginal_hi)],'paired_width':float(hi-lo),'independent_width':float(marginal_hi-marginal_lo),'sessions_with_certified_U_higher':sum(r['paired']['lower']>0 for r in session_results),'sessions_with_certified_W_higher':sum(r['paired']['upper']<0 for r in session_results),'sessions_without_certified_sign':sum(r['paired']['lower']<=0<=r['paired']['upper'] for r in session_results),'sessions_where_two_global_corners_miss_a_bound':sum(r['paired']['lower']<min(r['two_global_corner_differences'])-1e-12 or r['paired']['upper']>max(r['two_global_corner_differences'])+1e-12 for r in session_results),'total_paired_dp_transitions':sum(r['paired']['dp_transitions'] for r in session_results),'elapsed_seconds':time.perf_counter()-started,'novelty_established':False,'scope':'Sharp finite-set AUC comparison only under the declared per-sequence onset contract; not a confidence interval, calibrated physical truth, new detector or external validation.'}
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
