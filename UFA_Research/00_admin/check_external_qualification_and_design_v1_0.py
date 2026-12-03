"""Verify pilot bytes and prospective cohort separation without fitting models."""
from pathlib import Path
from collections import Counter, defaultdict
import hashlib, json, struct

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT.parent / '.local_runtime/external_qualification_v0_1'
Q = ROOT / '04_data/external_qualification_v0_1'
D = ROOT / '04_data/external_recording_design_v1_0'

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    plan, records = read(Q/'plan_before_download.json'), read(Q/'content_records.json')
    config = read(Q/'config_before_parse.json')
    assert sha(Q/'plan_before_download.json') == config['plan_sha256']
    assert sha(LOCAL/config['wheel']['filename']) == config['wheel']['sha256']
    headers = []
    for planned, record in zip(plan['records'], records, strict=True):
        p = LOCAL/f"pilot_{planned['index']}.ulg"
        assert p.stat().st_size == planned['bytes'] == record['bytes']
        assert sha(p) == planned['sha256'] == record['sha256']
        with p.open('rb') as stream:
            header = stream.read(16)
        assert header[:7] == b'ULog\x01\x12\x35'
        start = struct.unpack('<Q', header[8:16])[0]
        assert start == record['start_timestamp']
        assert record['parse_success'] and record['required_sensor_schema']
        quality = record['quality']
        expected = quality['joint_finite_rows'] >= 256 and quality['strictly_increasing_timestamps'] and not record['file_corruption_flag']
        assert expected == record['future_norm_summary_schema_eligible']
        headers.append({'index':planned['index'], 'version':header[7], 'start_timestamp':start})
    assert (LOCAL/'pilot_0.ulg').read_bytes() == (LOCAL/'pilot_1.ulg').read_bytes()
    assert sum(r['future_norm_summary_schema_eligible'] for r in records) == 5
    short = [r for r in records if not r['future_norm_summary_schema_eligible']]
    assert len(short) == 1 and short[0]['quality']['rows'] == 138
    assert read(Q/'result.json')['qualification'] == 'CONTENT_GATE_INCOMPLETE_OR_FAILED'

    frozen, cohort, summary = read(D/'config_before_cohort.json'), read(D/'cohort_before_features.json'), read(D/'result.json')
    for name, digest in frozen['input_hashes'].items():
        assert sha(ROOT/name) == digest, name
    assert sha(ROOT/'00_admin/freeze_external_recording_cohort_v1_0.py') == frozen['script_sha256']
    mapping = read(ROOT/'01_sources/artifact_metadata/S38_uav_sead_audit/mapping_source.json')
    inventory = read(ROOT/'01_sources/artifact_metadata/S39_uav_sead_inventory_v0_2/current_tree_combined.json')
    bypath = {r['path']:r for r in inventory if r['type']=='file'}
    identities = [r['sha256'] for r in cohort]
    assert len(identities) == len(set(identities))
    assert not set(identities) & set(plan['future_cohort_excluded_identities'])
    groups, dates, counts = defaultdict(set), defaultdict(set), Counter()
    for r in cohort:
        item = bypath[r['path']]
        assert item['lfs']['oid'] == r['sha256'] and item['size'] == r['bytes']
        assert 0 < r['bytes'] <= 8*1024*1024 and r['dates']
        all_aliases = sorted(i['path'][10:-4] for i in inventory if i['type']=='file' and i['path'].startswith('ulg_files/') and i['path'].endswith('.ulg') and i.get('lfs',{}).get('oid')==r['sha256'])
        assert all_aliases == r['aliases']
        annotations = [a for key in r['aliases'] if key in mapping for a in mapping[key]['annotations']]
        classes = {a['class'] for a in annotations}
        assert classes == set(r['classes']) and 'Uncategorized' not in classes
        if r['label_state'] == 'labelled':
            assert classes and classes <= {'Normal','Mechanical','External Position','Global Position','Altitude'}
            assert not ('Normal' in classes and len(classes)>1)
            assert r['label'] == (0 if classes == {'Normal'} else 1)
        else:
            assert r['label_state']=='unannotated' and not any(key in mapping for key in r['aliases']) and r['label'] is None
        groups[r['group']].add(r['fold'])
        for day in r['dates']:
            dates[day].add(r['fold'])
        counts[(r['label_state'], r['group'])] += 1
    assert all(len(f)==1 for f in groups.values()) and all(len(f)==1 for f in dates.values())
    for role, cap, quota, budget in [('labelled',12,120,256*1024*1024),('unannotated',6,60,128*1024*1024)]:
        rows = [r for r in cohort if r['label_state']==role]
        assert len(rows)<=quota and sum(r['bytes'] for r in rows)<=budget
        assert all(n<=cap for (state,g),n in counts.items() if state==role)
    memberships = []
    for f in range(3):
        test = [r for r in cohort if r['label_state']=='labelled' and r['fold']==f]
        train = [r for r in cohort if r['label_state']=='labelled' and r['fold']!=f]
        unknown = [r for r in cohort if r['label_state']=='unannotated' and r['fold']!=f]
        tc, trc = Counter(r['label'] for r in test), Counter(r['label'] for r in train)
        assert tc[0]>=2 and tc[1]>=2 and trc[0]>0 and trc[1]>0 and unknown
        assert not {r['group'] for r in test} & {r['group'] for r in train+unknown}
        expected = summary['folds'][f]
        assert expected['test_labels']=={'normal':tc[0],'named_anomaly':tc[1]}
        assert expected['training_labels']=={'normal':trc[0],'named_anomaly':trc[1]}
        assert expected['unknown_training_recordings']==len(unknown)
        memberships.append({'fold':f,'test_ids':[r['identity'] for r in test], 'Q_and_W_labelled_train_ids':[r['identity'] for r in train], 'U_additional_unannotated_train_ids':[r['identity'] for r in unknown], 'W_negative_weight_before_content_gates':{'numerator':trc[0]+len(unknown),'denominator':trc[0]}, 'status':'PROSPECTIVE_ONLY_RECHECK_AFTER_CONTENT_EXCLUSIONS'})
    assert len(cohort)==113 and summary['selected_bytes']==sum(r['bytes'] for r in cohort)
    assert summary['new_model_fits']==0 and not summary['features_extracted'] and not summary['raw_content_acquired_for_selected_experiment']
    (D/'prospective_memberships.json').write_text(json.dumps(memberships,indent=2)+'\n',encoding='utf-8')
    report={'date':'2026-12-03','checks_passed':True,'pilot_headers':headers,'pilot_paths_verified':6,'pilot_unique_identities':5,'pilot_eligible_paths':5,'short_pilot_failure_preserved':True,'prospective_unique_identities':len(cohort),'prospective_date_components':len(groups),'pilot_identity_overlap':0,'identity_or_shared_calendar_date_fold_leakage':False,'cohort_metadata_and_budgets_verified':True,'frozen_input_hashes_verified':True,'new_model_fits':0,'limitation':'Independent byte/header and manifest checks; sensor schema counts rely on the same pyulog parse, not an independent ULog parser. Calendar dates are dependence proxies, not confirmed flight IDs.'}
    (ROOT/'07_logs/part_85_86_integrity_checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report,indent=2))

if __name__ == '__main__':
    main()
