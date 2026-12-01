"""Analyse release filename associations only; not physical-flight identity."""
from collections import Counter,defaultdict
from pathlib import Path
import csv,hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/idfds_filename_provenance_v0_1'
INPUT=ROOT/'04_data/aircraft_candidate_audit_v0_1/pixhawk_directory.csv'


def main():
    if OUT.exists():raise RuntimeError('Refusing filename-audit overwrite')
    source=list(csv.DictReader(INPUT.open(encoding='utf-8')))
    raw={Path(r['path']).stem:r['path'] for r in source if r['path'].endswith('.ulg')}
    grouped={int(re.search(r'/vuelo_(\d+)_sync\.csv$',r['path'])[1]):r['path'] for r in source if '/Grouped flights/' in r['path'] and r['is_directory']=='False'}
    links=defaultdict(Counter);witness={};unparsed=[]
    for row in source:
        path=row['path']
        if row['is_directory']=='True' or '/UnGrouped flights/' not in path:continue
        match=re.search(r'/lap_(\d+)/(log_\d+_\d{4}-\d+-\d+-\d+-\d+-\d+)_(.+)$',path)
        if not match:unparsed.append(path);continue
        lap=int(match[1]);prefix=match[2];links[lap][prefix]+=1;witness.setdefault((lap,prefix),path)
    assert set(links)==set(grouped)==set(range(1,121)) and not unparsed
    # Connected components retain every named source in ambiguous folders.
    # They are candidate non-overlap blocks, not inferred independent flights.
    parent={i:i for i in links}
    def find(i):
        while parent[i]!=i:i=parent[i]
        return i
    def union(a,b):
        a,b=find(a),find(b)
        if a!=b:parent[max(a,b)]=min(a,b)
    by_source=defaultdict(list)
    for lap,prefixes in links.items():
        for prefix in prefixes:by_source[prefix].append(lap)
    for laps in by_source.values():
        for lap in laps[1:]:union(laps[0],lap)
    roots=sorted({find(i) for i in links});components={root:f'C{index+1:03d}' for index,root in enumerate(roots)}
    maprows=[];edges=[]
    for lap,prefixes in sorted(links.items()):
        names=sorted(prefixes)
        status='multiple_named_sources' if len(names)>1 else 'single_named_source_with_raw_path' if names[0] in raw else 'single_named_source_without_raw_path'
        maprows.append(dict(lap=lap,grouped_csv=grouped[lap],named_sources=json.dumps(names),
            ungrouped_file_count=sum(prefixes.values()),status=status,candidate_component=components[find(lap)],
            content_identity_verified=False,physical_flight_identity_verified=False))
        for prefix,count in sorted(prefixes.items()):
            edges.append(dict(lap=lap,named_source=prefix,prefixed_member_count=count,raw_path=raw.get(prefix,''),
                witness_path=witness[(lap,prefix)],candidate_component=components[find(lap)]))
    stats=[]
    for prefix,laps in sorted(by_source.items()):
        stats.append(dict(named_source=prefix,associated_lap_count=len(laps),lap_ids=json.dumps(sorted(laps)),raw_path_present=prefix in raw,
            candidate_component=components[find(laps[0])]))
    summary=dict(date='2026-12-01',source_inventory_sha256=hashlib.sha256(INPUT.read_bytes()).hexdigest(),
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        grouped_csvs=len(grouped),lap_folders=len(links),raw_ulg_paths=len(raw),named_source_prefixes=len(by_source),association_edges=len(edges),
        status_counts=dict(Counter(r['status'] for r in maprows)),unparsed_paths=unparsed,
        candidate_graph_components=len(roots),candidate_component_sizes=dict(sorted(Counter(r['candidate_component'] for r in maprows).items())),
        ambiguous_laps=[r['lap'] for r in maprows if r['status']=='multiple_named_sources'],
        missing_raw_path_laps=[r['lap'] for r in maprows if r['status']=='single_named_source_without_raw_path'],
        limits='Filename-level associations only. Content identity and physical flight identity unverified; components are candidate source-nonoverlap blocks, not proven independent flights. No predictor, numerical telemetry or operational capability evaluated.')
    OUT.mkdir(parents=True)
    for name,rows in [('lap_map.csv',maprows),('source_edges.csv',edges),('source_summary.csv',stats)]:
        with (OUT/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
