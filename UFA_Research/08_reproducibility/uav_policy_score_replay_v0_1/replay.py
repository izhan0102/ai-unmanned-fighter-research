"""Portable Python-standard-library score analysis; no model fitting or raw features."""
from pathlib import Path
from collections import defaultdict
import argparse,csv,gzip,hashlib,json,math,statistics,sys
ARMS=('Q','U','W')
def require(value,message):
    if not value:raise ValueError(message)
def near(a,b):return a is None and b is None or a is not None and b is not None and abs(a-b)<=1e-12
def metrics(labels,scores):
    bins=defaultdict(lambda:[0,0])
    for label,score in zip(labels,scores,strict=True):bins[score][label]+=1
    positives=sum(labels);negative=len(labels)-positives;seen=tp=0;terms=[]
    for score in sorted(bins,reverse=True):
        n,p=bins[score];seen+=n+p;tp+=p
        if positives:terms.append(p/positives*tp/seen)
    below=0;concordance=[]
    for score in sorted(bins):
        n,p=bins[score];concordance.append(p*(below+n/2));below+=n
    return {'n':len(labels),'positives':positives,'negatives':negative,'ap':math.fsum(terms) if positives else None,'auc':math.fsum(concordance)/(positives*negative) if positives and negative else None,'constant_score_ap':positives/len(labels) if positives else None}
def fixtures():
    cases=[([1,0],[1.,0.],1.,1.),([1,0],[0.,1.],.5,0.),([1,0],[.5,.5],.5,.5),([1,0,1],[.5,.5,.1],7/12,.25),([0,0],[1.,2.],None,None),([1,1],[1.,2.],1.,None)]
    for labels,scores,ap,auc in cases:
        result=metrics(labels,scores);require(near(result['ap'],ap) and near(result['auc'],auc),'Hand-derived rank fixture failed')
    return len(cases)
def csv_rows(path):
    with path.open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def summary(values):
    total=math.fsum(values);leave=[(total-v)/(len(values)-1) for v in values]
    return {'mean':total/len(values),'median':statistics.median(values),'positive':sum(v>1e-12 for v in values),'negative':sum(v < -1e-12 for v in values),'tied':sum(abs(v)<=1e-12 for v in values),'leave_one_session_mean_range':[min(leave),max(leave)]}
def analyze(root):
    manifest=json.loads((root/'manifest.json').read_text(encoding='utf-8'));count=0
    for item in manifest['files']:
        p=root/item['path'];require(p.resolve().is_relative_to(root.resolve()),'Manifest path escapes package')
        require(p.is_file() and p.stat().st_size==item['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==item['sha256'],'Checksum mismatch: '+item['path']);count+=1
    fixture_count=fixtures();inputs=root/'inputs';reference=json.loads((inputs/'result.json').read_text(encoding='utf-8'));meta=json.loads((inputs/'feature_export_metadata.json').read_text(encoding='utf-8'))
    with gzip.open(inputs/'predictions.csv.gz','rt',encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    require(len(rows)==46967,'Unexpected prediction row count');keys=set();sessions=defaultdict(list);flights=defaultdict(list)
    for row in rows:
        require(set(row)=={'flight','session','timestamp_ns','source_label','Q_score','U_score','W_score'},'Unexpected score schema')
        key=(row['flight'],int(row['timestamp_ns']));require(key not in keys,'Duplicate prediction identity');keys.add(key)
        row['label']=int(row['source_label']);require(row['label'] in {0,1},'Invalid label')
        for arm in ARMS:row[arm]=float(row[arm+'_score']);require(math.isfinite(row[arm]),'Nonfinite score')
        sessions[row['session']].append(row);flights[row['flight']].append(row)
    require(len(sessions)==12 and sum(r['label'] for r in rows)==7680,'Unexpected evaluation population')
    cases={c['flight']:c for c in meta['cases']};require(not any(cases[name]['unknown'] for name in flights),'Unknown source entered evaluation')
    stored=csv_rows(inputs/'session_metrics.csv');require(len(stored)==36,'Unexpected session metrics count');aps=defaultdict(list);replayed=[]
    for session,selected in sorted(sessions.items()):
        labels=[r['label'] for r in selected]
        for arm in ARMS:
            m=metrics(labels,[r[arm] for r in selected]);target=[r for r in stored if r['session']==session and r['arm']==arm];require(len(target)==1,'Missing/duplicate metric row');target=target[0]
            for name in ['n','positives','negatives']:require(m[name]==int(target[name]),'Metric denominator mismatch')
            for name in ['ap','auc','constant_score_ap']:require(near(m[name],float(target[name]) if target[name] else None),'Metric mismatch: '+name)
            aps[arm].append(m['ap']);replayed.append({'session':session,'arm':arm,**m})
    for arm in ARMS:
        require(near(math.fsum(aps[arm])/12,reference['macro_session_ap'][arm]),'Macro AP mismatch')
        pooled=metrics([r['label'] for r in rows],[r[arm] for r in rows])
        require(all(near(pooled[v],reference['pooled_secondary'][arm][v]) for v in ['ap','auc']),'Pooled metric mismatch')
    paired=csv_rows(inputs/'paired_effects.csv');require(len(paired)==12,'Unexpected paired row count')
    for name,left,right in [('U_minus_W_ap','U','W'),('U_minus_Q_ap','U','Q'),('W_minus_Q_ap','W','Q')]:
        values=[a-b for a,b in zip(aps[left],aps[right],strict=True)];computed=summary(values);target=reference['comparisons'][name]
        for field in ['mean','median']:require(near(computed[field],target[field]),'Paired summary mismatch')
        for field in ['positive','negative','tied']:require(computed[field]==target[field],'Effect sign count mismatch')
        require(all(near(a,b) for a,b in zip(computed['leave_one_session_mean_range'],target['leave_one_session_mean_range'],strict=True)),'Influence mismatch')
        for session,value in zip(sorted(sessions),values,strict=True):require(near(value,float(next(r for r in paired if r['session']==session)[name])),'Paired row mismatch')
    fits=json.loads((inputs/'fit_log.json').read_text(encoding='utf-8'));members=csv_rows(inputs/'fit_membership.csv');require(len(fits)==36 and len(members)==1692,'Membership population mismatch')
    for fit in fits:
        selected=[r for r in members if r['fit_id']==fit['fit_id']];require(len(selected)==47,'Missing membership rows')
        require(sum(int(r['training_rows']) for r in selected)==fit['training_rows'],'Training membership mismatch')
        test={r['flight'] for r in selected if int(r['evaluation_rows'])};train={r['flight'] for r in selected if int(r['training_rows'])};require(not test&train,'Train/test file intersection')
        require(not {cases[n]['raw_name_candidate'] for n in test}&{cases[n]['raw_name_candidate'] for n in train},'Candidate source intersection')
        require(sum(int(r['evaluation_rows']) for r in selected)==len(sessions[fit['heldout_session']]),'Test membership mismatch')
        require(all(cases[n]['session']==fit['heldout_session'] for n in test),'Heldout membership mismatch')
        if fit['arm'] in {'U','W'}:
            pair=next(r for r in fits if r['heldout_session']==fit['heldout_session'] and r['arm']=='Q');require(abs(fit['weight_mass']-(pair['training_rows']+2054))<1e-8,'Class mass mismatch');require(near(fit['positive_weight_mass'],pair['positive_weight_mass']),'Positive mass mismatch')
    precision=[]
    for decimals in [None,12,10,8,6,4]:
        changes=[]
        for session,selected in sorted(sessions.items()):
            labels=[r['label'] for r in selected];ap={}
            for arm in ['U','W']:ap[arm]=metrics(labels,[r[arm] if decimals is None else round(r[arm],decimals) for r in selected])['ap']
            changes.append(ap['U']-ap['W'])
        precision.append({'decimal_places':'full' if decimals is None else decimals,**summary(changes),'per_session_delta':dict(zip(sorted(sessions),changes,strict=True))})
    primary=reference['comparisons']['U_minus_W_ap'];stable=all(r['mean']>0 and r['leave_one_session_mean_range'][0]<0 for r in precision)
    return {'passed':True,'checksummed_files':count,'hand_derived_metric_fixtures':fixture_count,'prediction_rows':len(rows),'session_metric_rows_recomputed':36,'pooled_metric_sets_recomputed':3,'membership_rows_checked':len(members),'primary_U_minus_W':summary([a-b for a,b in zip(aps['U'],aps['W'],strict=True)]),'precision_sensitivity':precision,'positive_mean_and_sign_reversing_deletion_at_all_declared_precisions':stable,'max_absolute_mean_change_across_declared_precisions':max(abs(r['mean']-primary['mean']) for r in precision),'new_model_fits':0,'scope':'Saved-score analysis and metadata consistency only. Training is not rerun; no raw features, physical truth, external validation or novelty verified.','python':sys.version.split()[0]}
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--output',type=Path,help='Write report to a NEW file; inputs are never changed');args=parser.parse_args()
    try:
        result=analyze(Path(__file__).resolve().parent)
        if args.output:
            require(not args.output.exists(),'Output already exists');args.output.parent.mkdir(parents=True,exist_ok=True);args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(result,indent=2));return 0
    except (ValueError,KeyError,OSError) as error:print('REPLAY FAILED: '+str(error),file=sys.stderr);return 1
if __name__=='__main__':raise SystemExit(main())
