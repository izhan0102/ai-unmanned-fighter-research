"""Raw ZIP directory and exact name-level correspondence; no telemetry access."""
from pathlib import Path, PurePosixPath
import collections
import csv
import hashlib
import json
import zipfile
from audit_alfa_directory_v0_1 import BudgetRanges
import probe_idfds_provenance_v0_2 as ranges

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_raw_link_audit_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_csv(path, rows, fields):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)

def main():
    assert not OUT.exists(), 'Refusing output replacement'
    OUT.mkdir()
    source = ROOT / '01_sources/artifact_metadata/S27_alfa_record.json'
    folders_path = ROOT / '04_data/alfa_directory_audit_v0_1/folder_inventory.csv'
    protocol = ROOT / '00_admin/alfa_raw_link_protocol_v0_1.md'
    f = next(x for x in json.loads(source.read_text(encoding='utf-8'))['files'] if x['name'] == 'raw.zip')
    ranges.CACHE = ROOT.parent / '.local_runtime/alfa_directory_cache'
    remote = BudgetRanges({'size': f['size'], 'checksum': 'ALFA:' + f['computed_md5'],
                           'links': {'self': f['download_url']}})
    result = {'date': '2026-12-02', 'source': f, 'cap_bytes': 2_000_000,
              'input_hashes': {str(p.relative_to(ROOT)): sha(p) for p in [source, folders_path, protocol,
                               Path(ranges.__file__), ROOT / '00_admin/audit_alfa_directory_v0_1.py']},
              'numeric_members_read': 0, 'archive_md5_verified': False}
    try:
        with zipfile.ZipFile(remote) as z:
            rows = [{'path': i.filename, 'is_directory': i.is_dir(), 'bytes': i.file_size,
                     'compressed_bytes': i.compress_size, 'crc32': f'{i.CRC:08x}'} for i in z.infolist()]
        write_csv(OUT / 'raw_directory.csv', rows, ['path', 'is_directory', 'bytes', 'compressed_bytes', 'crc32'])
        with folders_path.open(encoding='utf-8', newline='') as stream:
            folders = list(csv.DictReader(stream))
        by_name = collections.defaultdict(list)
        for row in rows:
            if not row['is_directory']:
                by_name[PurePosixPath(row['path']).name].append(row['path'])
        links = []
        for folder in folders:
            expected = 'carbonZ_' + folder['filename_datetime'] + '.bag'
            candidates = by_name.get(expected, [])
            links.append({'processed_folder': folder['exact_folder'], 'expected_raw_basename': expected,
                          'candidate_count': len(candidates), 'raw_candidate_path': candidates[0] if len(candidates) == 1 else '',
                          'all_candidates_json': json.dumps(candidates),
                          'status': 'unique_name_match' if len(candidates) == 1 else 'missing' if not candidates else 'ambiguous',
                          'shared_content_verified': False, 'physical_flight_independence_verified': False})
        write_csv(OUT / 'name_correspondence.csv', links, list(links[0]))
        groups = collections.Counter(x['raw_candidate_path'] for x in links if x['status'] == 'unique_name_match')
        result.update(success=True, directory_entries=len(rows), bag_entries=sum(r['path'].endswith('.bag') for r in rows),
                      duplicate_exact_paths=len(rows)-len({r['path'] for r in rows}),
                      processed_folders=len(links), correspondence_status_counts=dict(collections.Counter(x['status'] for x in links)),
                      distinct_unique_candidate_paths=len(groups), candidates_shared_by_multiple_folders=sum(n > 1 for n in groups.values()),
                      folders_per_candidate_distribution=dict(sorted(collections.Counter(groups.values()).items())))
    except Exception as error:
        result.update(success=False, error=f'{type(error).__name__}: {error}')
    result.update(requests=remote.requests, requested_bytes=remote.requested,
                  scope='Directory and names only; no verified shared content, physical-flight count, split assignment or leakage conclusion.')
    (OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k not in {'input_hashes', 'requests', 'source'}}, indent=2))

if __name__ == '__main__':
    main()
