from pathlib import Path
import hashlib,json,zipfile
from probe_idfds_provenance_v0_2 import ROOT,CACHE,CachedRanges
OUT=ROOT/'04_data/clock_study_source_v0_1'
MEMBER='Holybro Pixhawk/processed/Grouped flights/vuelo_32_sync.csv'


if __name__=='__main__':
    if OUT.exists():raise RuntimeError('Refusing source-acquisition evidence overwrite')
    freeze=json.loads((ROOT/'00_admin/clock_study_source_freeze_v0_1.json').read_text())
    for name,digest in freeze['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    OUT.mkdir(parents=True)
    file=next(f for f in json.loads((ROOT/'01_sources/artifact_metadata/S21_fixedwing_record.json').read_text())['files'] if f['key']=='Holybro Pixhawk.zip')
    remote=CachedRanges(file);target=CACHE/'part38_grouped32_full.csv';assert not target.exists()
    result=dict(date='2026-12-02',member=MEMBER,acquired=False,whole_archive_checksum_verified=False)
    try:
        data=bytearray()
        with zipfile.ZipFile(remote) as z:
            info=z.getinfo(MEMBER);assert info.file_size==11340248 and info.CRC==int('b84bb504',16)
            with z.open(info) as stream:
                while True:
                    block=stream.read(524288)
                    if not block:break
                    data.extend(block)
                    if len(data)>11340248:raise ValueError('Frozen member-size cap exceeded')
        assert len(data)==11340248;target.write_bytes(data)
        result.update(acquired=True,bytes=len(data),sha256=hashlib.sha256(data).hexdigest(),expected_crc32='b84bb504',
            whole_member_crc_verified_by_zipfile=True,local_source=str(target.relative_to(ROOT.parent)))
    except Exception as error:result['error']=f'{type(error).__name__}: {error}'
    result['ranges']=remote.requests
    (OUT/'acquisition.json').write_text(json.dumps(result,indent=2));print(json.dumps({k:v for k,v in result.items() if k!='ranges'},indent=2))
