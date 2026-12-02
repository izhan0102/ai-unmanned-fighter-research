"""Bounded ZIP directory metadata only; no numerical telemetry extraction."""
from pathlib import Path
import csv
import hashlib
import json
import zipfile
import probe_idfds_provenance_v0_2 as ranges

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_directory_audit_v0_1'
CAP = 2_000_000

class BudgetRanges(ranges.CachedRanges):
    def __init__(self, file):
        super().__init__(file)
        self.requested = 0

    def read(self, n=-1):
        n = self.size - self.position if n < 0 else min(n, self.size - self.position)
        if n > 0:
            if self.requested + n > CAP:
                raise ValueError('Total range-body budget exceeded')
            self.requested += n
        return super().read(n)

def main():
    assert not OUT.exists(), 'Refusing output replacement'
    OUT.mkdir()
    ranges.CACHE = ROOT.parent / '.local_runtime/alfa_directory_cache'
    source = ROOT / '01_sources/artifact_metadata/S27_alfa_record.json'
    protocol = ROOT / '00_admin/alfa_directory_audit_protocol_v0_1.md'
    record = json.loads(source.read_text(encoding='utf-8'))
    f = next(x for x in record['files'] if x['name'] == 'processed.zip')
    remote = BudgetRanges({'size': f['size'], 'checksum': 'ALFA:' + f['computed_md5'],
                           'links': {'self': f['download_url']}})
    result = {'date': '2026-12-02', 'source': f, 'cap_bytes': CAP,
              'protocol_sha256': hashlib.sha256(protocol.read_bytes()).hexdigest(),
              'registry_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'range_helper_sha256': hashlib.sha256(Path(ranges.__file__).read_bytes()).hexdigest(),
              'numeric_members_read': 0, 'archive_md5_verified': False}
    try:
        with zipfile.ZipFile(remote) as z:
            rows = [{'path': i.filename, 'is_directory': i.is_dir(), 'bytes': i.file_size,
                     'compressed_bytes': i.compress_size, 'crc32': f'{i.CRC:08x}'}
                    for i in z.infolist()]
        with (OUT / 'processed_directory.csv').open('w', encoding='utf-8', newline='') as s:
            writer = csv.DictWriter(s, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
        result.update(success=True, directory_entries=len(rows),
                      csv_file_entries=sum(not r['is_directory'] and r['path'].lower().endswith('.csv') for r in rows),
                      duplicate_exact_paths=len(rows)-len({r['path'] for r in rows}))
    except Exception as error:
        result.update(success=False, error=f'{type(error).__name__}: {error}')
    result.update(requests=remote.requests, requested_bytes=remote.requested,
                  scope='ZIP directory only; CRCs are declarations, not verified member checksums; no inferred flight count.')
    (OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in result.items() if k not in {'requests', 'source'}}, indent=2))

if __name__ == '__main__':
    main()
