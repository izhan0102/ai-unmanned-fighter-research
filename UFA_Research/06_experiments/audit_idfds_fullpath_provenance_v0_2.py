"""Correct the prior lossy numeric-lap key: use complete relative folder paths."""
from pathlib import Path,PurePosixPath
from collections import defaultdict,Counter
import csv,hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/idfds_fullpath_provenance_v0_2'


def folder_key(path):
    marker='Holybro Pixhawk/processed/UnGrouped flights/'
    if not path.startswith(marker):raise ValueError('Unexpected ungrouped root')
    tail=PurePosixPath(path[len(marker):])
    if len(tail.parts)<2:raise ValueError('File has no containing folder')
    return str(tail.parent)


def main():
    if OUT.exists():raise RuntimeError('Refusing corrected mapping overwrite')
    source=ROOT/'04_data/aircraft_candidate_audit_v0_1/pixhawk_directory.csv'
    rows=list(csv.DictReader(source.open(encoding='utf-8')))
    links=defaultdict(Counter);witness={}
    raw={PurePosixPath(r['path']).stem:r['path'] for r in rows if r['path'].endswith('.ulg')}
    grouped={int(re.search(r'/vuelo_(\d+)_sync\.csv$',r['path'])[1]):r['path'] for r in rows if '/Grouped flights/' in r['path'] and r['is_directory']=='False'}
    for r in rows:
        if '/UnGrouped flights/' not in r['path'] or r['is_directory']=='True':continue
        key=folder_key(r['path']);base=PurePosixPath(r['path']).name
        match=re.match(r'(log_\d+_\d{4}-\d+-\d+-\d+-\d+-\d+)_',base)
        if not match:raise ValueError(f'Unparsed source prefix: {base}')
        prefix=match[1];links[key][prefix]+=1;witness.setdefault((key,prefix),r['path'])
    maps=[];edges=[]
    for key,prefixes in sorted(links.items()):
        parts=PurePosixPath(key).parts;top=len(parts)==1
        leaf=int(parts[-1].removeprefix('lap_'))
        names=sorted(prefixes);assert len(names)==1,'Do not force ambiguous full-path source assignment'
        prefix=names[0]
        maps.append(dict(folder_key=key,is_top_level=top,leaf_lap_number=leaf,named_source=prefix,
            topic_files=sum(prefixes.values()),raw_path=raw.get(prefix,''),
            grouped_numeric_counterpart=grouped.get(leaf,'') if top else '',
            content_correspondence_verified=False,physical_flight_identity_verified=False))
        edges.append(dict(folder_key=key,named_source=prefix,topic_files=prefixes[prefix],witness_path=witness[(key,prefix)],raw_path=raw.get(prefix,'')))
    assert len(maps)==121 and sum(r['is_top_level'] for r in maps)==120
    summary=dict(date='2026-12-01',supersedes='Part 36 numeric-lap mapping; nested paths were conflated',
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        exact_folders=len(maps),top_level_folders=120,nested_folders=[r['folder_key'] for r in maps if not r['is_top_level']],
        distinct_named_sources=len({r['named_source'] for r in maps}),raw_ulg_paths=len(raw),
        top_level_single_source_with_raw_path=sum(r['is_top_level'] and bool(r['raw_path']) for r in maps),
        top_level_missing_raw_path=[r['folder_key'] for r in maps if r['is_top_level'] and not r['raw_path']],
        folders_with_multiple_named_sources=0,source_folder_counts=dict(Counter(r['named_source'] for r in maps)),
        limits='Complete-path naming associations only; no independent-flight count or content identity established. Nested folders are retained separately, not dropped or assigned to a grouped CSV.')
    OUT.mkdir(parents=True)
    for name,data in [('folder_map.csv',maps),('source_edges.csv',edges)]:
        with (OUT/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
