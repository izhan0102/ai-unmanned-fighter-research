"""Check descriptive metadata counts and preserved source/document bytes."""
from pathlib import Path
import csv,hashlib,json,subprocess,zlib
ROOT=Path(__file__).resolve().parents[1]


def main():
    acquisition=json.loads((ROOT/'07_logs/part_35_source_acquisition.json').read_text())
    acquired=[s for s in acquisition['sources'] if s['acquired']]
    for s in acquired:assert hashlib.sha256((ROOT/s['path']).read_bytes()).hexdigest()==s['sha256']
    audit=json.loads((ROOT/'07_logs/part_35_remote_directory_audit.json').read_text())
    actual={}
    for a in audit['archives']:
        rows=list(csv.DictReader((ROOT/a['directory_inventory']).open(encoding='utf-8')))
        files=[r for r in rows if r['is_directory']=='False']
        assert len(rows)==a['entries'] and len(files)==a['files']
        assert sum(int(r['declared_uncompressed_bytes']) for r in rows)==a['declared_uncompressed_bytes']
        assert sum(r['bytes'] for r in a['http_ranges'])==a['downloaded_directory_bytes']
        assert all(r['end']-r['start']+1==r['bytes'] and r['bytes']<=4000000 for r in a['http_ranges'])
        actual[a['name']]=rows
    docs=json.loads((ROOT/'07_logs/part_35_archive_documentation.json').read_text())
    doc_hashes=[]
    for archive in docs['archives']:
        for doc in archive['docs']:
            data=(ROOT/doc['path']).read_bytes();digest=hashlib.sha256(data).hexdigest();assert digest==doc['sha256']
            row=next(r for r in actual[archive['archive']] if r['path']==doc['member'])
            assert f'{zlib.crc32(data):08x}'==row['declared_crc32']
            assert len(data)==int(row['declared_uncompressed_bytes'])==doc['bytes']
            doc_hashes.append(digest)
    assert len(doc_hashes)==2 and len(set(doc_hashes))==1
    pix=actual['Holybro Pixhawk.zip'];speed=actual['Speedybee DataSet.zip']
    assert sum('/Grouped flights/' in r['path'] and r['is_directory']=='False' for r in pix)==120
    assert sum(r['path'].endswith('.ulg') for r in pix)==13
    assert sum(r['path'].endswith('.csv') for r in pix)==17210
    assert sum(r['path'].endswith('.csv') for r in speed)==222
    wind=json.loads((ROOT/'01_sources/artifact_metadata/S20_wind_record.json').read_text())
    assert wind['metadata']['access_right']=='restricted' and not wind.get('files')
    fixed=json.loads((ROOT/'01_sources/artifact_metadata/S21_fixedwing_record.json').read_text())
    assert fixed['metadata']['access_right']=='open' and fixed['metadata']['license']['id']=='cc-by-4.0'
    previous=subprocess.check_output(['git','show','HEAD:UFA_Research/04_data/source_register.csv'])
    assert (ROOT/'04_data/source_register.csv').read_bytes().startswith(previous)
    old=json.loads(subprocess.check_output(['git','show','HEAD:UFA_Research/07_logs/manifest.json']))
    allowed={'README.md','04_data/source_register.csv','04_data\\source_register.csv'}
    assert all(r['path'] in allowed or hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in old['files'])
    report=dict(date='2026-12-01',passed=True,acquired_source_hashes_verified=len(acquired),
        directory_entries_verified=len(pix)+len(speed),README_member_crcs_verified=2,byte_identical_readmes=True,
        numeric_flight_data_loaded=False,new_models_fitted=0,prior_evidence_preserved=True,
        limits='Local metadata/hash/count checks; complete remote archives and independence of flights remain unverified.')
    (ROOT/'07_logs/part_35_source_checks.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
