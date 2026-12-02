"""Acquire three frozen, CRC-verified members using bounded partial HTTP reads."""
from pathlib import Path
import hashlib
import json
import zipfile
import zlib
import probe_idfds_provenance_v0_2 as ranges

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_content_case_v0_1'
CACHE = ROOT.parent / '.local_runtime/alfa_content_case_v0_1'
CAP = 32_000_000
BLOCK = 1_048_576

class ChunkedRanges(ranges.CachedRanges):
    total = 0

    def read(self, n=-1):
        n = self.size - self.position if n < 0 else min(n, self.size - self.position)
        if n <= 0:
            return b''
        if self.total + n > CAP:
            raise ValueError('Total range-body budget exceeded')
        blocks = []
        while n:
            count = min(n, BLOCK)
            ChunkedRanges.total += count
            blocks.append(super().read(count))
            n -= count
        return b''.join(blocks)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    assert not OUT.exists() and not CACHE.exists(), 'Refusing case replacement'
    OUT.mkdir(); CACHE.mkdir(parents=True)
    ranges.CACHE = ROOT.parent / '.local_runtime/alfa_directory_cache'
    record_path = ROOT / '01_sources/artifact_metadata/S27_alfa_record.json'
    protocol = ROOT / '00_admin/alfa_content_correspondence_protocol_v0_1.md'
    files = json.loads(record_path.read_text(encoding='utf-8'))['files']
    base = 'carbonZ_2018-07-18-15-53-31'
    selections = [('raw.zip', 'raw/' + base + '.bag', 'raw.bag')]
    for cut in (1, 2):
        name = f'{base}_{cut}_engine_failure'
        selections.append(('processed.zip', f'processed/{name}/{name}.bag', f'cut_{cut}.bag'))
    result = {'date': '2026-12-02', 'protocol_sha256': sha(protocol),
              'registry_sha256': sha(record_path), 'cap_bytes': CAP, 'members': [], 'archives': []}
    for archive in ('raw.zip', 'processed.zip'):
        f = next(x for x in files if x['name'] == archive)
        remote = ChunkedRanges({'size': f['size'], 'checksum': 'ALFA:' + f['computed_md5'],
                                'links': {'self': f['download_url']}})
        try:
            with zipfile.ZipFile(remote) as z:
                for _, name, local in (x for x in selections if x[0] == archive):
                    info = z.getinfo(name)
                    assert info.file_size < 200_000_000
                    target = CACHE / local; digest = hashlib.sha256(); crc = 0; count = 0
                    with z.open(info) as stream, target.open('xb') as sink:
                        while data := stream.read(BLOCK):
                            count += len(data); assert count <= info.file_size
                            digest.update(data); crc = zlib.crc32(data, crc); sink.write(data)
                    assert count == info.file_size and crc == info.CRC
                    result['members'].append({'archive': archive, 'member': name,
                        'local_path': str(target.relative_to(ROOT.parent)), 'bytes': count,
                        'compressed_bytes': info.compress_size, 'crc32': f'{crc:08x}',
                        'sha256': digest.hexdigest(), 'whole_member_crc_verified': True})
        except Exception as error:
            result['failure'] = f'{type(error).__name__}: {error}'
        result['archives'].append({'archive': archive, 'file_metadata': f, 'requests': remote.requests,
                                   'whole_archive_md5_verified': False})
        if 'failure' in result:
            break
    result['requested_bytes'] = ChunkedRanges.total
    result['success'] = 'failure' not in result and len(result['members']) == 3
    (OUT / 'acquisition.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k != 'archives'}, indent=2))

if __name__ == '__main__':
    main()
