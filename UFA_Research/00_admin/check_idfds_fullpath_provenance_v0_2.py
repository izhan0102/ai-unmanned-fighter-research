"""Independently check full-path keys and explicitly reject the old collision."""
from pathlib import Path
from collections import defaultdict,Counter
import csv,hashlib,json,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]


def main():
    source=ROOT/'04_data/aircraft_candidate_audit_v0_1/pixhawk_directory.csv'
    rows=list(csv.DictReader(source.open(encoding='utf-8')))
    expected=defaultdict(Counter)
    for row in rows:
        p=row['path']
        if '/UnGrouped flights/' not in p or row['is_directory']=='True':continue
        parent,base=p.rsplit('/',1);key=parent.split('/UnGrouped flights/',1)[1]
        tokens=base.split('_');prefix='_'.join(tokens[:3]);expected[key][prefix]+=1
    out=ROOT/'04_data/idfds_fullpath_provenance_v0_2'
    maps=list(csv.DictReader((out/'folder_map.csv').open(encoding='utf-8')))
    assert len(maps)==121 and {r['folder_key'] for r in maps}==set(expected)
    raw={Path(r['path']).stem:r['path'] for r in rows if r['path'].endswith('.ulg')}
    for m in maps:
        sources=expected[m['folder_key']];assert len(sources)==1
        prefix=next(iter(sources));assert m['named_source']==prefix and int(m['topic_files'])==sources[prefix]
        assert m['raw_path']==raw.get(prefix,'')
        assert (m['is_top_level']=='True')==('/' not in m['folder_key'])
        if '/' in m['folder_key']:assert m['grouped_numeric_counterpart']==''
        else:assert m['grouped_numeric_counterpart']
    a=next(r for r in maps if r['folder_key']=='lap_005/lap_032')
    b=next(r for r in maps if r['folder_key']=='lap_032')
    assert a['named_source'].startswith('log_84_') and b['named_source'].startswith('log_86_')
    assert a['named_source']!=b['named_source'] and int(a['topic_files'])==int(b['topic_files'])==141
    summary=json.loads((out/'summary.json').read_text())
    assert summary['top_level_single_source_with_raw_path']==116
    assert set(summary['top_level_missing_raw_path'])=={'lap_117','lap_118','lap_119','lap_120'}
    assert len({m['named_source'] for m in maps})==summary['distinct_named_sources']==14
    assert hashlib.sha256(source.read_bytes()).hexdigest()==summary['source_sha256']
    assert hashlib.sha256((ROOT/'06_experiments/audit_idfds_fullpath_provenance_v0_2.py').read_bytes()).hexdigest()==summary['script_sha256']
    test=subprocess.run([sys.executable,'-m','unittest','test_idfds_fullpath_provenance_v0_2'],cwd=ROOT/'06_experiments',capture_output=True,text=True)
    assert test.returncode==0,test.stderr
    result=dict(date='2026-12-01',passed=True,exact_folder_rows_verified=121,top_level_rows=120,nested_rows=1,
        source_names=14,top_level_raw_matches=116,nested_collision_regression=test.stderr,
        superseded_claim='Part 36 conflated nested lap_005/lap_032 with root lap_032; its mixed-source claim and source graph must not be used.',
        limits='Corrected metadata semantics; physical-flight identity and numerical grouped/ungrouped correspondence still unverified.')
    (ROOT/'07_logs/part_37_fullpath_checks.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
