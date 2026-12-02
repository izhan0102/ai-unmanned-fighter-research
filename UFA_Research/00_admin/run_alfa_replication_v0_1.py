"""Select and acquire a second provenance case; no detector or state decoding."""
from pathlib import Path, PurePosixPath
from collections import defaultdict
import csv
import hashlib
import json
import sys
import zipfile
import zlib
import acquire_alfa_content_case_v0_1 as acquisition
import probe_idfds_provenance_v0_2 as ranges

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_replication_case_v0_1'
CACHE = ROOT.parent / '.local_runtime/alfa_replication_case_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_csv(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))

def select():
    assert not OUT.exists(), 'Refusing selection replacement'
    OUT.mkdir()
    raw_path = ROOT / '04_data/alfa_raw_link_audit_v0_1/raw_directory.csv'
    processed_path = ROOT / '04_data/alfa_directory_audit_v0_1/processed_directory.csv'
    links_path = ROOT / '04_data/alfa_raw_link_audit_v0_1/name_correspondence.csv'
    raw = {r['path']: r for r in read_csv(raw_path)}
    processed = read_csv(processed_path); groups = defaultdict(list)
    for row in read_csv(links_path):
        assert row['status'] == 'unique_name_match'
        groups[row['raw_candidate_path']].append(row['processed_folder'])
    ranking = []
    for path, folders in groups.items():
        if len(folders) < 2 or path == 'raw/carbonZ_2018-07-18-15-53-31.bag':
            continue
        bags = [r for r in processed if r['path'].endswith('.bag') and str(PurePosixPath(r['path']).parent) in folders]
        assert len(bags) == len(folders)
        members = [raw[path]] + sorted(bags, key=lambda r: r['path'])
        compressed = sum(int(r['compressed_bytes']) for r in members)
        if compressed < 31_000_000 and all(int(r['bytes']) < 200_000_000 for r in members):
            ranking.append({'raw_path': path, 'compressed_member_bytes': compressed, 'members': members})
    ranking.sort(key=lambda r: (r['compressed_member_bytes'], r['raw_path']))
    assert ranking
    protocol = ROOT / '00_admin/alfa_replication_protocol_v0_1.md'
    config = {'date': '2026-12-02', 'selection_rule': 'Minimum summed compressed size among frozen eligible shared-name groups',
              'ranking': ranking, 'selected_rank': 0, 'selected': ranking[0], 'cap_bytes': 32_000_000,
              'input_hashes': {str(p.relative_to(ROOT)): sha(p) for p in [raw_path, processed_path, links_path, protocol]},
              'new_model_fits': 0}
    (OUT / 'selection_before_acquisition.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'selected': ranking[0], 'eligible_groups': len(ranking)}, indent=2))

def acquire():
    target = OUT / 'acquisition.json'
    assert not target.exists() and not CACHE.exists(), 'Refusing acquisition replacement'
    config_path = OUT / 'selection_before_acquisition.json'
    config = json.loads(config_path.read_text(encoding='utf-8'))
    for path, expected in config['input_hashes'].items():
        assert sha(ROOT / path) == expected
    CACHE.mkdir(parents=True)
    ranges.CACHE = ROOT.parent / '.local_runtime/alfa_directory_cache'
    acquisition.ChunkedRanges.total = 0
    registry = ROOT / '01_sources/artifact_metadata/S27_alfa_record.json'
    files = json.loads(registry.read_text(encoding='utf-8'))['files']
    result = {'date': '2026-12-02', 'selection_sha256': sha(config_path), 'cap_bytes': config['cap_bytes'],
              'acquisition_helper_sha256': sha(Path(acquisition.__file__)), 'members': [], 'archives': []}
    chosen = config['selected']['members']
    for archive in ['raw.zip', 'processed.zip']:
        f = next(r for r in files if r['name'] == archive)
        remote = acquisition.ChunkedRanges({'size': f['size'], 'checksum': 'ALFA:' + f['computed_md5'], 'links': {'self': f['download_url']}})
        try:
            with zipfile.ZipFile(remote) as z:
                members = [r for r in chosen if r['path'].startswith('raw/' if archive == 'raw.zip' else 'processed/')]
                for index, row in enumerate(members, 1):
                    info = z.getinfo(row['path'])
                    assert info.file_size == int(row['bytes']) and f'{info.CRC:08x}' == row['crc32']
                    role = 'raw' if archive == 'raw.zip' else f'cut_{index}'
                    local = CACHE / (role + '.bag'); digest = hashlib.sha256(); crc = 0; count = 0
                    with z.open(info) as stream, local.open('xb') as sink:
                        while data := stream.read(1_048_576):
                            count += len(data); assert count <= info.file_size
                            digest.update(data); crc = zlib.crc32(data, crc); sink.write(data)
                    assert count == info.file_size and crc == info.CRC
                    result['members'].append({'archive': archive, 'member': info.filename, 'role': role,
                        'local_path': str(local.relative_to(ROOT.parent)), 'bytes': count, 'compressed_bytes': info.compress_size,
                        'crc32': f'{crc:08x}', 'sha256': digest.hexdigest(), 'whole_member_crc_verified': True})
                    print(f'Verified {role}: {count} bytes', flush=True)
        except Exception as error:
            result['failure'] = f'{type(error).__name__}: {error}'
        result['archives'].append({'archive': archive, 'file_metadata': f, 'requests': remote.requests, 'whole_archive_md5_verified': False})
        if 'failure' in result:
            break
    result['requested_bytes'] = acquisition.ChunkedRanges.total
    result['success'] = 'failure' not in result and len(result['members']) == len(chosen)
    target.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'success': result['success'], 'requested_bytes': result['requested_bytes']}, indent=2))

if __name__ == '__main__':
    {'select': select, 'acquire': acquire}[sys.argv[1]]()
