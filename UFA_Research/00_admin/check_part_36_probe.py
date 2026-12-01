"""Verify bounded-prefix evidence without inferring undocumented clock semantics."""
from pathlib import Path
import csv,hashlib,json,zlib
ROOT=Path(__file__).resolve().parents[1]


def main():
    path=ROOT/'04_data/idfds_provenance_probe_v0_2/probe.json'
    probe=json.loads(path.read_text())
    assert hashlib.sha256((ROOT/'00_admin/probe_idfds_provenance_v0_2.py').read_bytes()).hexdigest()==probe['script_sha256']
    assert hashlib.sha256((ROOT/'00_admin/idfds_provenance_probe_protocol_v0_1.md').read_bytes()).hexdigest()==probe['protocol_sha256']
    checks=[];readmes=0
    for archive in probe['archives']:
        for doc in archive['documents']:
            raw=(ROOT/doc['path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==doc['sha256']
            assert f'{zlib.crc32(raw):08x}'=='fbd1d986';readmes+=1
        for member in archive['selected_members']:
            if 'local_prefix' not in member:
                checks.append(dict(selected_number=member['selected_number'],acquired=False,error=member.get('error')));continue
            raw=(ROOT.parent/member['local_prefix']).read_bytes()
            assert len(raw)==member['prefix_bytes']<=32768 and hashlib.sha256(raw).hexdigest()==member['prefix_sha256']
            lines=raw.decode('utf-8-sig').splitlines()
            complete_header=len(lines)>1
            if not complete_header:assert member['columns'] is None and not member['first_two_identifier_time_rows']
            else:assert next(csv.reader([lines[0]]))==member['columns']
            checks.append(dict(selected_number=member['selected_number'],acquired=True,prefix_bytes=len(raw),
                newline_bytes=raw.count(b'\n'),complete_header=complete_header,whole_member_crc_verified=False))
    report=dict(date='2026-12-01',passed=True,selected_members=checks,additional_readme_crc_checked=readmes,
        all_six_selected_ids_reached={c['selected_number'] for c in checks}=={1,2,60,61,117,120},
        complete_headers=sum(c.get('complete_header',False) for c in checks),
        clock_units_verified=False,source_content_identity_verified=False,new_fits=0,
        limits='Prefix/hash checks only. Local raw prefixes are ignored source cache; derived evidence tracked. No coverage or aircraft capability claim.')
    (ROOT/'07_logs/part_36_probe_checks.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
