"""Second implementation of counts and joins; do not import audit implementation."""
from pathlib import Path
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/uav_sead_metadata_audit_v0_2'
def read_csv(name):
    with (OUT/name).open(encoding='utf-8',newline='') as f:return list(csv.DictReader(f))
def main():
    result=json.loads((OUT/'result.json').read_text(encoding='utf-8'));
    for name,h in result['input_hashes'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    m=json.loads((ROOT/'01_sources/artifact_metadata/S38_uav_sead_audit/mapping_source.json').read_text(encoding='utf-8'));inventory=json.loads((ROOT/'01_sources/artifact_metadata/S39_uav_sead_inventory_v0_2/current_tree_combined.json').read_text(encoding='utf-8'))
    files={p['path']:p for p in inventory if p['type']=='file'};logs={p:v for p,v in files.items() if p.endswith('.ulg')};assert len(logs)==result['raw_ulg_paths']
    cc={c:0 for c in ['Normal','Mechanical','External Position','Global Position','Altitude','Uncategorized']};aa={c:0 for c in cc};rr={c:0 for c in cc};ranges=[];multi=repeat=0
    for key,record in m.items():
        objects=record['annotations'];classes={a['class'] for a in objects};multi+=len(classes)>1;repeat+=len(objects)>len(classes)
        for cls in classes:cc[cls]+=1
        for i,ann in enumerate(objects):
            aa[ann['class']]+=1
            for group in ann['ranges']:
                for start,end in group[1]:
                    assert isinstance(start,int) and isinstance(end,int) and 0<=start<end
                    ranges.append((key,i,ann['class'],group[0],start,end));rr[ann['class']]+=1
    assert cc=={'Normal':900,'Mechanical':47,'External Position':197,'Global Position':41,'Altitude':78,'Uncategorized':141}
    assert sum(cc.values())==result['class_file_memberships']==1404 and len(m)==result['unique_mapping_keys']==1396
    assert multi==result['files_with_multiple_classes']==8 and repeat==result['files_with_repeated_class_objects']==3
    for row in result['class_counts']:assert cc[row['source_class']]==row['unique_file_memberships'] and aa[row['source_class']]==row['annotation_objects'] and rr[row['source_class']]==row['interval_records']
    assert sum(aa.values())==len(read_csv('annotation_objects.csv'))==result['annotation_objects']==1407
    saved=read_csv('interval_records.csv');assert len(saved)==len(ranges)==568
    assert [(r['key'],int(r['annotation_index']),r['class'],r['topic'],int(r['start_source_tick']),int(r['end_source_tick'])) for r in saved]==ranges
    missing=sorted(k for k in m if 'ulg_files/'+k+'.ulg' not in logs);assert missing==result['mapping_keys_without_raw_path']
    unmatched=[p for p in logs if p[10:-4] not in m];assert len(unmatched)==result['raw_keys_without_mapping_count']==2573
    zeros=[p[10:-4] for p,v in logs.items() if v['size']==0];assert sorted(zeros)==result['zero_size_raw_keys'] and len(zeros)==4
    available={key for key in m if 'ulg_files/'+key+'.ulg' in logs and logs['ulg_files/'+key+'.ulg']['size']>0}
    assert len(available)==result['annotated_raw_paths_present_and_nonempty']==1393
    assert sum({a['class'] for a in m[key]['annotations']}=={'Normal'} for key in available)==result['normal_paths_present_and_nonempty']==898
    assert sum(bool({a['class'] for a in m[key]['annotations']}-{'Normal','Uncategorized'}) for key in available)==result['anomaly_paths_present_and_nonempty']==354
    assert sorted(set(zeros)&set(m))==result['zero_size_annotated_keys']
    assert sum(v['size'] for v in logs.values())==result['raw_path_bytes']
    grouping={}
    for path,v in logs.items():
        identity=('lfs_sha256',v['lfs']['oid']) if 'lfs' in v else ('git_blob_oid',v['oid'])
        grouping.setdefault(identity,[]).append(path[10:-4])
    assert len(grouping)==result['unique_remote_content_identities']==3951
    duplicate=[(identity,keys) for identity,keys in grouping.items() if len(keys)>1];assert len(duplicate)==15
    saved=json.loads((OUT/'duplicate_remote_identity_groups.json').read_text(encoding='utf-8'));assert {tuple(sorted(v)) for _,v in duplicate}=={tuple(g['path_keys']) for g in saved}
    assert sum(g['remote_size_bytes']>0 for g in saved)==result['nonempty_duplicate_remote_identity_groups']==14
    assert sum(g['remote_size_bytes']>0 and g['distinct_annotation_class_sets']>1 for g in saved)==result['nonempty_duplicate_groups_with_different_annotated_class_sets']==1
    for g in saved:
        sizes={logs['ulg_files/'+key+'.ulg']['size'] for key in g['path_keys']};assert sizes=={g['remote_size_bytes']}
        cls={tuple(sorted({a['class'] for a in m[key]['annotations']})) for key in g['path_keys'] if key in m};assert len(cls)==g['distinct_annotation_class_sets']
    old=json.loads((ROOT/'01_sources/artifact_metadata/S39_uav_sead_inventory_v0_2/paper_revision_api.json').read_text(encoding='utf-8'));oldpaths={v['rfilename'] for v in old['siblings']}
    assert set(logs)=={p for p in oldpaths if p.endswith('.ulg')}
    assert set(files)-oldpaths=={'README.md'} and not oldpaths-set(files)
    assert (ROOT/'01_sources/artifact_metadata/S39_uav_sead_inventory_v0_2/paper_revision_mapping.json').read_bytes()==(ROOT/'01_sources/artifact_metadata/S38_uav_sead_audit/mapping_source.json').read_bytes()
    acq=json.loads((ROOT/'07_logs/part_57_inventory_acquisition.json').read_text(encoding='utf-8'));pages=[]
    for entry in acq['records']:
        if 'current_tree_page_' in entry.get('file',''):
            body=(ROOT/entry['file']).read_bytes();assert hashlib.sha256(body).hexdigest()==entry['sha256'];pages.extend(json.loads(body))
    assert pages==inventory and len({p['path'] for p in pages})==len(pages)
    assert len([entry for entry in acq['records'] if 'current_tree_page_' in entry.get('file','')])==5
    assert all('rel="next"' in entry['link_header'] for entry in acq['records'][:4]) and 'rel="next"' not in acq['records'][4]['link_header']
    report={'passed':True,'unique_mapping_keys':1396,'class_memberships':1404,'annotation_objects':1407,'interval_records_checked':568,'raw_paths_joined':3968,'inventory_pages_checked':5,'mapping_equal_to_paper_revision':True,'count_discrepancy_resolved_by_multilabel_membership':True,'remote_metadata_only':True,'telemetry_downloaded':False,'model_fits':0,'checker_independence':'Separate implementation in same workspace, not external personnel.'}
    (ROOT/'07_logs/part_59_metadata_checks.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
