"""Acquire two prespecified CSV folders for a passive preprocessing audit."""
from pathlib import Path, PurePosixPath
import csv
import hashlib
import json
import sys
import zipfile
import zlib
import acquire_alfa_content_case_v0_1 as acquisition
import probe_idfds_provenance_v0_2 as ranges

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_annotation_replay_v0_1'
CACHE = ROOT.parent / '.local_runtime/alfa_annotation_replay_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_csv(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))

def select():
    assert not OUT.exists(); OUT.mkdir()
    directory = ROOT / '04_data/alfa_directory_audit_v0_1/processed_directory.csv'
    manifest = ROOT / '04_data/alfa_evidence_manifest_v0_1/manifest.csv'
    protocol = ROOT / '00_admin/alfa_annotation_replay_protocol_v0_1.md'
    members = read_csv(directory); evidence = read_csv(manifest)
    def entries(folder):
        return sorted([r for r in members if str(PurePosixPath(r['path']).parent) == folder and r['path'].endswith('.csv')], key=lambda r: r['path'])
    unknown = [r['processed_folder'] for r in evidence if r['filename_annotation_category'] == 'unknown_explicit']
    assert len(unknown) == 1
    ranking = []
    for row in evidence:
        if row['filename_annotation_category'] == 'normal_named':
            selected = entries(row['processed_folder'])
            ranking.append({'folder': row['processed_folder'], 'compressed_bytes': sum(int(r['compressed_bytes']) for r in selected), 'members': selected})
    ranking.sort(key=lambda r: (r['compressed_bytes'], r['folder']))
    unknown_members = entries(unknown[0]); assert unknown_members and ranking
    selections = [{'role': 'unknown', 'folder': unknown[0], 'members': unknown_members},
                  {'role': 'normal_named_control', **ranking[0]}]
    for case in selections:
        assert all(int(r['bytes']) < 20_000_000 for r in case['members'])
    assert sum(int(r['compressed_bytes']) for c in selections for r in c['members']) < 11_000_000
    config = {'date': '2026-12-02', 'selections': selections, 'control_ranking': ranking, 'cap_bytes': 12_000_000,
              'input_hashes': {str(p.relative_to(ROOT)): sha(p) for p in [directory, manifest, protocol]}, 'new_model_fits': 0}
    (OUT / 'selection_before_acquisition.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'selected': [{'role': c['role'], 'folder': c['folder'], 'csv_members': len(c['members']),
                                  'compressed_bytes': sum(int(r['compressed_bytes']) for r in c['members'])} for c in selections]}, indent=2))

def acquire():
    assert not (OUT / 'acquisition.json').exists() and not CACHE.exists()
    config_path = OUT / 'selection_before_acquisition.json'
    config = json.loads(config_path.read_text(encoding='utf-8'))
    for path, expected in config['input_hashes'].items():
        assert sha(ROOT / path) == expected
    CACHE.mkdir(parents=True); ranges.CACHE = ROOT.parent / '.local_runtime/alfa_directory_cache'
    acquisition.CAP = config['cap_bytes']; acquisition.ChunkedRanges.total = 0
    record = ROOT / '01_sources/artifact_metadata/S27_alfa_record.json'
    metadata = next(r for r in json.loads(record.read_text(encoding='utf-8'))['files'] if r['name'] == 'processed.zip')
    remote = acquisition.ChunkedRanges({'size': metadata['size'], 'checksum': 'ALFA:' + metadata['computed_md5'],
                                       'links': {'self': metadata['download_url']}})
    result = {'date': '2026-12-02', 'selection_sha256': sha(config_path), 'registry_sha256': sha(record),
              'cap_bytes': config['cap_bytes'], 'file_metadata': metadata, 'members': [], 'whole_archive_md5_verified': False}
    try:
        with zipfile.ZipFile(remote) as z:
            for case in config['selections']:
                folder = CACHE / case['role']; folder.mkdir()
                for row in case['members']:
                    info = z.getinfo(row['path'])
                    assert info.file_size == int(row['bytes']) and f'{info.CRC:08x}' == row['crc32']
                    target = folder / PurePosixPath(info.filename).name; h = hashlib.sha256(); crc = 0; count = 0
                    with z.open(info) as stream, target.open('xb') as sink:
                        while block := stream.read(1_048_576):
                            count += len(block); assert count <= info.file_size
                            h.update(block); crc = zlib.crc32(block, crc); sink.write(block)
                    assert count == info.file_size and crc == info.CRC
                    result['members'].append({'role': case['role'], 'member': info.filename,
                        'local_path': str(target.relative_to(ROOT.parent)), 'bytes': count, 'crc32': f'{crc:08x}',
                        'sha256': h.hexdigest(), 'whole_member_crc_verified': True})
                print(f"Verified {case['role']}: {len(case['members'])} CSV members", flush=True)
        result['success'] = True
    except Exception as error:
        result.update(success=False, error=f'{type(error).__name__}: {error}')
    result.update(requests=remote.requests, requested_bytes=acquisition.ChunkedRanges.total)
    (OUT / 'acquisition.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'success': result['success'], 'complete_members': len(result['members']), 'requested_bytes': result['requested_bytes']}, indent=2))

if __name__ == '__main__':
    {'select': select, 'acquire': acquire}[sys.argv[1]]()
