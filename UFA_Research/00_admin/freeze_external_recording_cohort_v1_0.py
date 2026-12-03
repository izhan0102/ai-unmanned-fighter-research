"""Create a bounded, identity/date-grouped experiment manifest before predictors."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import date,datetime,timezone
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'04_data/external_recording_design_v1_0';SEED='uav-sead-recording-policy-v1-2026-12-03'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(*v):return hashlib.sha256(('\0'.join((SEED,)+v)).encode()).hexdigest()
def dates(key):
    out=set()
    for y,m,d in re.findall(r'(?<!\d)(20\d{2})[-_](\d{1,2})[-_](\d{1,2})(?!\d)',key):
        try:out.add(date(int(y),int(m),int(d)).isoformat())
        except ValueError:pass
    return sorted(out)
def main():
    assert not OUT.exists();OUT.mkdir()
    paths=['01_sources/artifact_metadata/S39_uav_sead_inventory_v0_2/current_tree_combined.json','01_sources/artifact_metadata/S38_uav_sead_audit/mapping_source.json','04_data/external_qualification_v0_1/plan_before_download.json','04_data/external_qualification_v0_1/result.json','00_admin/external_recording_experiment_protocol_v1_0.md','06_experiments/offline_weighted_ridge_v0_1.py']
    tree,mapping,pilot,qualified=[json.loads((ROOT/p).read_text()) for p in paths[:4]]
    assert qualified['all_planned_paths_parse'] and qualified['duplicate_alias_bytes_equal']
    config={'recorded_utc':datetime.now(timezone.utc).isoformat(),'input_hashes':{p:sha(ROOT/p) for p in paths},'script_sha256':sha(Path(__file__)),'seed':SEED,'source_revision':pilot['revision'],'predictive_outcomes_inspected':False,'feature_aggregates_computed':False,'new_model_fits':0}
    (OUT/'config_before_cohort.json').write_text(json.dumps(config,indent=2)+'\n',encoding='utf-8')
    identities=defaultdict(list)
    for item in tree:
        if item['type']=='file' and item['path'].startswith('ulg_files/') and item['path'].endswith('.ulg'):
            identity=('sha256:'+item['lfs']['oid']) if 'lfs' in item else 'git:'+item['oid'];identities[identity].append(item)
    parent={}
    def find(x):
        parent.setdefault(x,x)
        if parent[x]!=x:parent[x]=find(parent[x])
        return parent[x]
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:parent[max(a,b)]=min(a,b)
    raw=[]
    for identity,items in sorted(identities.items()):
        keys=sorted(i['path'][10:-4] for i in items);ds=sorted({d for k in keys for d in dates(k)})
        for d in ds:find(d)
        for d in ds[1:]:union(ds[0],d)
        annotated=[k for k in keys if k in mapping];classes=sorted({a['class'] for k in annotated for a in mapping[k].get('annotations',[])})
        sizes=sorted({i['size'] for i in items});cs=set(classes);known={'Normal','Uncategorized','Mechanical','External Position','Global Position','Altitude'};named=cs-{'Normal','Uncategorized'}
        reason=None;label=None;state=None
        if len(sizes)!=1:reason='alias_size_disagreement'
        elif sizes[0]<=0:reason='empty'
        elif not identity.startswith('sha256:'):reason='no_lfs_sha256'
        elif identity[7:] in pilot['future_cohort_excluded_identities']:reason='qualification_pilot'
        elif sizes[0]>8*1024*1024:reason='over_8MiB'
        elif not ds:reason='no_calendar_date_proxy'
        elif cs-known:reason='unrecognized_class'
        elif 'Uncategorized' in cs:reason='uncategorized_quarantine'
        elif 'Normal' in cs and named:reason='normal_anomaly_conflict'
        elif annotated and not cs:reason='mapped_without_class'
        elif cs=={'Normal'}:state='labelled';label=0
        elif named:state='labelled';label=1
        elif not annotated:state='unannotated'
        else:reason='unresolved_annotation_state'
        canonical=min(annotated or keys)
        raw.append({'identity':identity,'sha256':identity[7:] if identity.startswith('sha256:') else None,'aliases':keys,'canonical_key':canonical,'path':'ulg_files/'+canonical+'.ulg','bytes':sizes[0] if len(sizes)==1 else None,'classes':classes,'dates':ds,'label_state':state,'label':label,'initial_exclusion':reason})
    for row in raw:row['group']=find(row['dates'][0]) if row['dates'] else None
    chosen=[];ledger=[]
    for role,limit,budget,cap in [('labelled',120,256*1024*1024,12),('unannotated',60,128*1024*1024,6)]:
        used=0;count=0;groups=Counter()
        candidates=sorted((r for r in raw if r['initial_exclusion'] is None and r['label_state']==role),key=lambda r:(digest(role,r['identity']),r['identity']))
        for row in candidates:
            reason='quota_reached' if count>=limit else 'group_cap' if groups[row['group']]>=cap else 'byte_budget' if used+row['bytes']>budget else None
            ledger.append({'identity':row['identity'],'role':role,'selection_hash':digest(role,row['identity']),'selected':reason is None,'reason':reason})
            if reason is None:chosen.append(dict(row));used+=row['bytes'];count+=1;groups[row['group']]+=1
    groupcounts=defaultdict(Counter)
    for row in chosen:
        if row['label_state']=='labelled':groupcounts[row['group']][row['label']]+=1
    totals=Counter(r['label'] for r in chosen if r['label_state']=='labelled');foldcounts=[Counter() for _ in range(3)];assignment={}
    ordered=sorted(groupcounts,key=lambda g:(-sum(groupcounts[g].values()),-groupcounts[g][1],digest('fold_group',g)))
    for g in ordered:
        def score(f):return (sum(((foldcounts[f][c]+groupcounts[g][c])/max(totals[c],1))**2 for c in (0,1)),sum(foldcounts[f].values()),f)
        f=min(range(3),key=score);assignment[g]=f;foldcounts[f].update(groupcounts[g])
    for row in chosen:
        g=row['group']
        if g not in assignment:assignment[g]=int(digest('unknown_fold',g),16)%3
        row['fold']=assignment[g]
    folds=[]
    for f in range(3):
        test=[r for r in chosen if r['label_state']=='labelled' and r['fold']==f];train=[r for r in chosen if r['label_state']=='labelled' and r['fold']!=f];unknown=[r for r in chosen if r['label_state']=='unannotated' and r['fold']!=f]
        tc=Counter(r['label'] for r in test);trc=Counter(r['label'] for r in train)
        folds.append({'fold':f,'test_labels':{'normal':tc[0],'named_anomaly':tc[1]},'training_labels':{'normal':trc[0],'named_anomaly':trc[1]},'unknown_training_recordings':len(unknown),'test_groups':len({r['group'] for r in test}),'metadata_gate_passed':tc[0]>=2 and tc[1]>=2 and trc[0]>0 and trc[1]>0 and len(unknown)>0})
    result={'date':'2026-12-03','task_8_status':'FROZEN_CONDITIONAL_DESIGN' if all(r['metadata_gate_passed'] for r in folds) else 'FROZEN_STOP_METADATA_GATE_FAILED','selected_labelled':sum(r['label_state']=='labelled' for r in chosen),'selected_normal':totals[0],'selected_named_anomaly':totals[1],'selected_unannotated':sum(r['label_state']=='unannotated' for r in chosen),'selected_bytes':sum(r['bytes'] for r in chosen),'labelled_bytes':sum(r['bytes'] for r in chosen if r['label_state']=='labelled'),'unannotated_bytes':sum(r['bytes'] for r in chosen if r['label_state']=='unannotated'),'selected_date_components':len({r['group'] for r in chosen}),'folds':folds,'initial_exclusion_counts':dict(Counter(r['initial_exclusion'] for r in raw if r['initial_exclusion'])),'not_selected_counts':dict(Counter(r['reason'] for r in ledger if r['reason'])),'raw_content_acquired_for_selected_experiment':False,'features_extracted':False,'new_model_fits':0,'planned_real_fits':9,'no_prospective_onset_replication_claim':True,'scope':'Frozen metadata-admitted recording cohort. Per-object parse/quality gates and fold rechecks remain mandatory before any fit.'}
    for name,value in [('candidate_identity_ledger.json',raw),('selection_ledger.json',ledger),('cohort_before_features.json',sorted(chosen,key=lambda r:(r['label_state'],r['identity']))),('result.json',result)]: (OUT/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
