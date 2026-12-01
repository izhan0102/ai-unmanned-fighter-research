"""One exact public source member; narrow timestamp-only follow-up."""
from pathlib import Path
import csv,hashlib,json,shutil,sys,zipfile
from probe_idfds_provenance_v0_2 import ROOT,CACHE,CachedRanges
sys.path.insert(0,str(ROOT/'06_experiments'))
from ulog_timestamp_probe_v0_1 import parse_prefix
OUT=ROOT/'04_data/ulog_full_member_v0_1'
MEMBER='Holybro Pixhawk/rawdata/log_86_2025-8-22-12-18-38.ulg'
EXPECTED=145631608


def main():
    if OUT.exists():raise RuntimeError('Refusing full-member evidence overwrite')
    freeze=json.loads((ROOT/'00_admin/ulog_full_member_freeze_v0_1.json').read_text())
    for name,digest in freeze['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    required=2*EXPECTED+16777216
    if shutil.disk_usage(ROOT).free<required:raise RuntimeError('Insufficient free disk for bounded member acquisition')
    OUT.mkdir(parents=True)
    (OUT/'config_before_full_member.json').write_text(json.dumps(dict(date='2026-12-02',freeze=freeze,member=MEMBER,
        expected_bytes=EXPECTED,storage_threshold_bytes=required,storage_check_passed=True,new_models_fitted=0),indent=2))
    file=next(f for f in json.loads((ROOT/'01_sources/artifact_metadata/S21_fixedwing_record.json').read_text())['files'] if f['key']=='Holybro Pixhawk.zip')
    remote=CachedRanges(file);target=CACHE/'part38_log86_full.ulg';partial=CACHE/'part38_log86_full.partial'
    if target.exists() or partial.exists():raise RuntimeError('Refusing cached source overwrite')
    CACHE.mkdir(parents=True,exist_ok=True);digest=hashlib.sha256();size=0
    result=dict(date='2026-12-02',member=MEMBER,acquired=False,parsed=False,whole_archive_checksum_verified=False)
    try:
        with zipfile.ZipFile(remote) as z:
            info=z.getinfo(MEMBER)
            assert info.file_size==EXPECTED and info.CRC==int('f1823b9b',16)
            with z.open(info) as source,partial.open('wb') as out:
                while True:
                    chunk=source.read(2097152)
                    if not chunk:break
                    size+=len(chunk)
                    if size>EXPECTED:raise ValueError('Member exceeds frozen size')
                    out.write(chunk);digest.update(chunk)
                    if size%16777216==0:print(f'Acquired selected member: {size}/{EXPECTED} bytes',flush=True)
            assert size==EXPECTED
        partial.rename(target)
        result.update(acquired=True,member_bytes=size,sha256=digest.hexdigest(),local_source=str(target.relative_to(ROOT.parent)),
            whole_member_crc_verified_by_zipfile=True,expected_crc32='f1823b9b')
        parsed=parse_prefix(target.read_bytes());(OUT/'parsed_timestamp_metadata.json').write_text(json.dumps(parsed,indent=2))
        with (ROOT/'04_data/idfds_content_audit_v0_1/source_members/lap_032_vehicle_status.csv').open(newline='',encoding='utf-8-sig') as f:
            reader=csv.DictReader(f);anchors=[int(next(reader)['timestamp']) for _ in range(2)]
        times=parsed['vehicle_status_timestamps'];values=[r['timestamp_integer'] for r in times]
        matches={str(a):[r for r in times if r['timestamp_integer']==a] for a in anchors}
        adjacent=any(values[i:i+2]==anchors for i in range(len(values)-1))
        result.update(parsed=True,complete_frames=parsed['complete_frames'],vehicle_status_timestamps=len(times),anchors=anchors,
            anchor_matches=matches,anchors_adjacent=adjacent,partial_final_frame=parsed['partial_final_frame'],
            first_vehicle_timestamp=values[0] if values else None,last_vehicle_timestamp=values[-1] if values else None,
            limits='One source member, timestamp-only evidence. Not full-channel lineage, export-code attribution, UTC dating or physical-flight independence.')
    except Exception as error:result.update(error=f'{type(error).__name__}: {error}',bytes_read=size,partial_sha256=digest.hexdigest())
    result['ranges']=remote.requests
    (OUT/'result.json').write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!='ranges'},indent=2))


if __name__=='__main__':main()
