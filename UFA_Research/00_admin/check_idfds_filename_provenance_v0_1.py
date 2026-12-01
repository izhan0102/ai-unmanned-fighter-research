"""Verify filename associations using separate parsing and graph traversal."""
from pathlib import Path
from collections import defaultdict,Counter,deque
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/idfds_filename_provenance_v0_1'


def main():
    source=ROOT/'04_data/aircraft_candidate_audit_v0_1/pixhawk_directory.csv'
    rows=list(csv.DictReader(source.open(encoding='utf-8')))
    summary=json.loads((OUT/'summary.json').read_text())
    assert hashlib.sha256(source.read_bytes()).hexdigest()==summary['source_inventory_sha256']
    assert hashlib.sha256((ROOT/'06_experiments/audit_idfds_filename_provenance_v0_1.py').read_bytes()).hexdigest()==summary['script_sha256']
    expected=defaultdict(Counter);raw={Path(r['path']).stem for r in rows if r['path'].endswith('.ulg')}
    for r in rows:
        if '/UnGrouped flights/' not in r['path'] or r['is_directory']=='True':continue
        folder,base=r['path'].rsplit('/',1);lap=int(folder.rsplit('lap_',1)[1])
        parts=base.split('_');assert parts[0]=='log' and parts[1].isdigit() and len(parts)>=4
        prefix='_'.join(parts[:3]);expected[lap][prefix]+=1
    maps=list(csv.DictReader((OUT/'lap_map.csv').open(encoding='utf-8')))
    edges=list(csv.DictReader((OUT/'source_edges.csv').open(encoding='utf-8')))
    assert len(maps)==120 and len(edges)==121 and set(expected)==set(range(1,121))
    by_source=defaultdict(set);savedcomponents=defaultdict(set);status=Counter()
    for m in maps:
        lap=int(m['lap']);names=json.loads(m['named_sources']);assert names==sorted(expected[lap])
        assert sum(expected[lap].values())==int(m['ungrouped_file_count'])
        expected_status='multiple_named_sources' if len(names)>1 else 'single_named_source_with_raw_path' if names[0] in raw else 'single_named_source_without_raw_path'
        assert m['status']==expected_status;status[expected_status]+=1
        assert m['content_identity_verified']==m['physical_flight_identity_verified']=='False'
        savedcomponents[m['candidate_component']].add(lap)
        for name in names:
            by_source[name].add(lap)
            e=next(e for e in edges if int(e['lap'])==lap and e['named_source']==name)
            assert int(e['prefixed_member_count'])==expected[lap][name]
            assert bool(e['raw_path'])==(name in raw)
            assert any(r['path']==e['witness_path'] for r in rows)
    adjacency={i:set() for i in expected}
    for group in by_source.values():
        for lap in group:adjacency[lap].update(group-{lap})
    unseen=set(adjacency);components=[]
    while unseen:
        first=min(unseen);group={first};queue=deque([first]);unseen.remove(first)
        while queue:
            for other in adjacency[queue.popleft()] & unseen:
                unseen.remove(other);group.add(other);queue.append(other)
        components.append(group)
    assert {frozenset(g) for g in components}=={frozenset(g) for g in savedcomponents.values()}
    assert dict(status)==summary['status_counts'] and len(components)==summary['candidate_graph_components']
    assert {i for i,names in expected.items() if len(names)>1}=={32}
    assert {i for i,names in expected.items() if len(names)==1 and next(iter(names)) not in raw}=={117,118,119,120}
    assert set(expected[32].values())=={141}
    report=dict(date='2026-12-01',passed=True,verified_lap_rows=120,verified_source_edges=121,
        graph_components_verified_by_independent_BFS=len(components),status_counts=dict(status),
        lap32_source_topic_counts=dict(expected[32]),new_fits=0,
        limits='Separately implemented metadata checks; neither source-content identity nor independence of physical flights is verified.')
    (ROOT/'07_logs/part_36_filename_checks.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
