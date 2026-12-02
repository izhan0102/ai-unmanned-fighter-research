"""Descriptive annotation/inventory audit; no telemetry, prediction or fitting."""
from pathlib import Path,PurePosixPath
from collections import Counter,defaultdict
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'01_sources/artifact_metadata/S38_uav_sead_audit'
INVENTORY=ROOT/'01_sources/artifact_metadata/S39_uav_sead_inventory_v0_2'
OUT=ROOT/'06_experiments/results/uav_sead_metadata_audit_v0_2'
CLASSES=['Normal','Mechanical','External Position','Global Position','Altitude','Uncategorized']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def no_duplicates(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError('Duplicate JSON object key: '+k)
        result[k]=v
    return result
def read(p):return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=no_duplicates)
def write_csv(name,rows):
    with (OUT/name).open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
def main():
    assert not OUT.exists();OUT.mkdir(parents=True)
    mapping=read(SOURCE/'mapping_source.json');tree=read(INVENTORY/'current_tree_combined.json')
    assert isinstance(mapping,dict) and len({p['path'] for p in tree})==len(tree)
    logs=[p for p in tree if p['type']=='file' and PurePosixPath(p['path']).suffix=='.ulg'];assert all(p['path'].startswith('ulg_files/') for p in logs)
    by_key={p['path'][10:-4]:p for p in logs};assert len(by_key)==len(logs)
    identities=defaultdict(list);bybasename=defaultdict(list);inventory_rows=[]
    for p in sorted(logs,key=lambda p:p['path']):
        key=p['path'][10:-4];kind='lfs_sha256' if 'lfs' in p else 'git_blob_oid';identity=p.get('lfs',{}).get('oid',p['oid'])
        if 'lfs' in p:assert p['size']==p['lfs']['size']
        identities[(kind,identity)].append(key);bybasename[PurePosixPath(key).name].append(key)
        inventory_rows.append({'key':key,'path':p['path'],'remote_size_bytes':p['size'],'identity_kind':kind,'remote_identity':identity,'mapping_key_present':key in mapping})
    cases=[];annotations=[];intervals=[];issues=[];class_files=defaultdict(set);class_ann=Counter();combinations=Counter();empty_ranges=Counter();range_counts=Counter();topic_counts=Counter();repeated_class_files=[]
    for key,record in mapping.items():
        assert set(record)=={'annotations'} and isinstance(record['annotations'],list)
        anns=record['annotations'];classes=set();n_intervals=0;all_empty=True
        for j,ann in enumerate(anns):
            assert set(ann)=={'class','note','timestamp','ranges'} and ann['class'] in CLASSES and isinstance(ann['ranges'],list)
            cls=ann['class'];classes.add(cls);class_ann[cls]+=1;class_files[cls].add(key);n=0
            if not ann['ranges']:empty_ranges[cls]+=1
            for gi,group in enumerate(ann['ranges']):
                assert isinstance(group,list) and len(group)==2 and isinstance(group[0],str) and isinstance(group[1],list)
                topic,windows=group
                for wi,window in enumerate(windows):
                    assert isinstance(window,list) and len(window)==2
                    start,end=window;valid=type(start) is int and type(end) is int and start>=0 and end>start
                    if not valid:issues.append({'key':key,'annotation_index':j,'group_index':gi,'window_index':wi,'reason':'Invalid interval endpoints'})
                    intervals.append({'key':key,'annotation_index':j,'class':cls,'topic':topic,'group_index':gi,'window_index':wi,'start_source_tick':start,'end_source_tick':end,'valid_order_nonnegative_integer':valid})
                    n+=1;topic_counts[topic]+=1
            annotations.append({'key':key,'annotation_index':j,'class':cls,'annotation_created_timestamp':ann['timestamp'],'note_nonempty':bool(ann['note']),'range_group_count':len(ann['ranges']),'interval_count':n})
            n_intervals+=n;range_counts[cls]+=n;all_empty=all_empty and n==0
        combinations[tuple(sorted(classes))]+=1
        if len(anns)>len(classes):repeated_class_files.append(key)
        if not anns:issues.append({'key':key,'reason':'Empty annotations list'})
        if 'Normal' in classes and len(classes)>1:issues.append({'key':key,'reason':'Normal co-occurs with another class'})
        anomaly=bool(classes-{'Normal','Uncategorized'})
        if anomaly and all_empty:issues.append({'key':key,'reason':'Anomaly-class file without any interval'})
        cases.append({'key':key,'annotation_count':len(anns),'unique_class_count':len(classes),'classes':' | '.join(sorted(classes)),'normal_only':classes=={'Normal'},'uncategorized_only':classes=={'Uncategorized'},'has_anomaly_class':anomaly,'interval_count':n_intervals,'raw_path_present':key in by_key})
    duplicate_groups=[]
    for (kind,identity),members in sorted(identities.items()):
        if len(members)>1:
            annotated=[k for k in members if k in mapping]
            labelsets={tuple(sorted({a['class'] for a in mapping[k]['annotations']})) for k in annotated}
            duplicate_groups.append({'identity_kind':kind,'remote_identity':identity,'path_keys':sorted(members),'annotated_keys':sorted(annotated),'distinct_annotation_class_sets':len(labelsets),'remote_size_bytes':by_key[members[0]]['size'],'all_sizes_equal':len({by_key[k]['size'] for k in members})==1})
    oldmapping=INVENTORY/'paper_revision_mapping.json';oldapi=read(INVENTORY/'paper_revision_api.json')
    oldpaths={p['rfilename'] for p in oldapi['siblings']};currentpaths={p['path'] for p in tree if p['type']=='file'}
    missing=sorted(set(mapping)-set(by_key));unmapped=sorted(set(by_key)-set(mapping));sum_memberships=sum(map(len,class_files.values()))
    perclass=[{'source_class':c,'paper_class':'Mechanical and Electrical' if c=='Mechanical' else c,'unique_file_memberships':len(class_files[c]),'annotation_objects':class_ann[c],'annotations_with_empty_ranges':empty_ranges[c],'interval_records':range_counts[c]} for c in CLASSES]
    write_csv('class_counts.csv',perclass);write_csv('file_annotations.csv',cases);write_csv('annotation_objects.csv',annotations);write_csv('interval_records.csv',intervals);write_csv('raw_file_inventory.csv',inventory_rows)
    (OUT/'duplicate_remote_identity_groups.json').write_text(json.dumps(duplicate_groups,indent=2)+'\n')
    (OUT/'issues_and_unmatched_keys.json').write_text(json.dumps({'issues':issues,'mapping_keys_without_raw_path':missing,'raw_keys_without_mapping':unmapped,'repeated_class_annotation_files':repeated_class_files},indent=2)+'\n')
    report={'date':'2026-12-02','protocol_sha256':sha(ROOT/'00_admin/uav_sead_metadata_audit_protocol_v0_1.md'),'input_hashes':{str(p.relative_to(ROOT)):sha(p) for p in [SOURCE/'mapping_source.json',INVENTORY/'current_tree_combined.json',oldmapping,INVENTORY/'paper_revision_api.json']},'adapter_decisions_after_schema_inspection':['Use exact full POSIX relative key: ulg_files/<mapping-key>.ulg; no basename matching','Count each file once per distinct annotation class; preserve repeated objects separately','Mechanical is mapped to paper Mechanical and Electrical for count comparison only','Keep explicit Normal, Uncategorized, anomaly classes and missing mapping distinct','Range groups are [topic, [[start,end],...]]; audit integer order only, without inferring precise physical timing','Remote LFS SHA256 or git blob identity is server metadata, not local telemetry verification'],
      'unique_mapping_keys':len(mapping),'annotation_objects':len(annotations),'class_file_memberships':sum_memberships,'excess_memberships_over_unique_keys':sum_memberships-len(mapping),'files_with_multiple_classes':sum(c['unique_class_count']>1 for c in cases),'files_with_repeated_class_objects':len(repeated_class_files),'class_counts':perclass,'class_combinations':[{'classes':list(k),'files':v} for k,v in sorted(combinations.items())],'interval_records':len(intervals),'invalid_interval_records':sum(not r['valid_order_nonnegative_integer'] for r in intervals),'normal_only_files':sum(c['normal_only'] for c in cases),'uncategorized_only_files':sum(c['uncategorized_only'] for c in cases),'anomaly_class_files':sum(c['has_anomaly_class'] for c in cases),'raw_ulg_paths':len(logs),'raw_path_bytes':sum(p['size'] for p in logs),'raw_path_size_gib':sum(p['size'] for p in logs)/1024**3,'unique_remote_content_identities':len(identities),'duplicate_remote_identity_groups':len(duplicate_groups),'extra_paths_sharing_remote_identity':sum(len(g['path_keys'])-1 for g in duplicate_groups),'duplicate_groups_with_different_annotated_class_sets':sum(g['distinct_annotation_class_sets']>1 for g in duplicate_groups),'basename_collision_groups':sum(len(v)>1 for v in bybasename.values()),'matched_mapping_keys':len(mapping)-len(missing),'mapping_keys_without_raw_path':missing,'raw_keys_without_mapping_count':len(unmapped),'paper_mapping_byte_identical_to_current':oldmapping.read_bytes()==(SOURCE/'mapping_source.json').read_bytes(),'paper_revision_raw_ulg_paths':sum(PurePosixPath(p).suffix=='.ulg' for p in oldpaths),'files_added_since_paper_revision':sorted(currentpaths-oldpaths),'files_removed_since_paper_revision':sorted(oldpaths-currentpaths),'issues':issues,'telemetry_downloaded':False,'model_fits':0,'external_predictive_validation':False,'scope':'Annotation and remote metadata consistency only; no aircraft fault diagnosis, physical truth certification or operational detector.'}
    zero_keys=sorted(k for k,p in by_key.items() if p['size']==0)
    report.update({'refinement_after_initial_audit':'Separate empty objects from nonempty remote duplicate identities; initial v0_1 outputs preserved. No model outcomes or thresholds inspected.',
        'zero_size_raw_keys':zero_keys,'zero_size_raw_paths':len(zero_keys),'zero_size_annotated_keys':sorted(set(zero_keys)&set(mapping)),
        'nonempty_duplicate_remote_identity_groups':sum(g['remote_size_bytes']>0 for g in duplicate_groups),
        'nonempty_duplicate_groups_with_different_annotated_class_sets':sum(g['remote_size_bytes']>0 and g['distinct_annotation_class_sets']>1 for g in duplicate_groups),
        'annotated_raw_paths_present_and_nonempty':sum(c['raw_path_present'] and by_key[c['key']]['size']>0 for c in cases),
        'normal_paths_present_and_nonempty':sum(c['normal_only'] and c['raw_path_present'] and by_key[c['key']]['size']>0 for c in cases),
        'anomaly_paths_present_and_nonempty':sum(c['has_anomaly_class'] and c['raw_path_present'] and by_key[c['key']]['size']>0 for c in cases)})
    (OUT/'result.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k not in {'class_combinations','class_counts','input_hashes','adapter_decisions_after_schema_inspection'}},indent=2))
if __name__=='__main__':main()
