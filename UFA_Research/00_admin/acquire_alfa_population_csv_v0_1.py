"""Verified full processed archive, CSV allowlist only, no model/aircraft execution."""
from pathlib import Path, PurePosixPath
import csv
import hashlib
import json
import shutil
import stat
import urllib.request
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_population_annotation_v0_1'
CACHE = ROOT.parent / '.local_runtime/alfa_population_annotation_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    assert not OUT.exists() and not CACHE.exists(), 'Refusing source/output replacement'
    OUT.mkdir(); CACHE.mkdir(parents=True)
    registry = ROOT / '01_sources/artifact_metadata/S27_alfa_record.json'
    inventory = ROOT / '04_data/alfa_directory_audit_v0_1/processed_directory.csv'
    protocol = ROOT / '00_admin/alfa_population_annotation_protocol_v0_1.md'
    file = next(r for r in json.loads(registry.read_text(encoding='utf-8'))['files'] if r['name'] == 'processed.zip')
    with inventory.open(encoding='utf-8', newline='') as stream:
        members = [r for r in csv.DictReader(stream) if r['path'].endswith('.csv')]
    assert len(members) == 1590 and sum(int(r['bytes']) for r in members) == 346_327_239
    assert shutil.disk_usage(CACHE).free > 1_000_000_000
    result = {'date': '2026-12-02', 'file_metadata': file,
              'input_hashes': {str(p.relative_to(ROOT)): sha(p) for p in [registry, inventory, protocol]},
              'response_cap_bytes': 300_000_000, 'csv_uncompressed_cap_bytes': 400_000_000, 'members': []}
    try:
        target = CACHE / 'processed.zip'; h = hashlib.sha256(); md5 = hashlib.md5(); count = 0
        request = urllib.request.Request(file['download_url'], headers={'User-Agent': 'Academic offline preprocessing reproducibility audit'})
        with urllib.request.urlopen(request, timeout=45) as response, target.open('xb') as sink:
            assert response.status == 200
            result['http_status'] = response.status
            last_report = 0
            while block := response.read(1_048_576):
                if count == 0:
                    assert block.startswith(b'PK\x03\x04'), 'Response is not the expected ZIP'
                count += len(block); assert count <= file['size'] and count <= result['response_cap_bytes']
                h.update(block); md5.update(block); sink.write(block)
                if count - last_report >= 32_000_000:
                    print(f'Downloaded {count:,} / {file["size"]:,} bytes', flush=True); last_report = count
        assert count == file['size'] and md5.hexdigest() == file['computed_md5']
        result['archive'] = {'local_path': str(target.relative_to(ROOT.parent)), 'bytes': count,
                             'sha256': h.hexdigest(), 'md5': md5.hexdigest(), 'registry_md5_verified': True}
        base = (CACHE / 'csv').resolve(); base.mkdir()
        total = 0
        with zipfile.ZipFile(target) as z:
            for index, row in enumerate(members, 1):
                name = row['path']; relative = PurePosixPath(name)
                assert not relative.is_absolute() and '..' not in relative.parts and '\\' not in name and ':' not in name
                path = (base / Path(*relative.parts)).resolve(); assert path.is_relative_to(base)
                info = z.getinfo(name)
                assert not stat.S_ISLNK(info.external_attr >> 16) and info.file_size == int(row['bytes']) and f'{info.CRC:08x}' == row['crc32']
                path.parent.mkdir(parents=True, exist_ok=True); digest = hashlib.sha256(); crc = 0; size = 0
                with z.open(info) as source, path.open('xb') as sink:
                    while block := source.read(1_048_576):
                        size += len(block); assert size <= info.file_size
                        digest.update(block); crc = zlib.crc32(block, crc); sink.write(block)
                total += size; assert total <= result['csv_uncompressed_cap_bytes']
                assert size == info.file_size and crc == info.CRC
                result['members'].append({'member': name, 'local_path': str(path.relative_to(ROOT.parent)),
                                         'bytes': size, 'crc32': f'{crc:08x}', 'sha256': digest.hexdigest()})
                if index % 400 == 0:
                    print(f'Verified {index} / {len(members)} CSV members', flush=True)
        assert total == 346_327_239
        result.update(success=True, csv_uncompressed_bytes=total)
    except Exception as error:
        result.update(success=False, error=f'{type(error).__name__}: {error}')
    (OUT / 'acquisition.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'success': result['success'], 'csv_members': len(result['members']), 'archive': result.get('archive'), 'error': result.get('error')}, indent=2))

if __name__ == '__main__':
    main()
