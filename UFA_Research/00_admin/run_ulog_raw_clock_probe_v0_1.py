"""Acquire a bounded raw-log prefix and trace two existing timestamp anchors."""
from pathlib import Path
import csv,hashlib,json,sys,zipfile
from probe_idfds_provenance_v0_2 import ROOT,CACHE,CachedRanges
sys.path.insert(0,str(ROOT/'06_experiments'))
from ulog_timestamp_probe_v0_1 import parse_prefix
OUT=ROOT/'04_data/ulog_raw_clock_probe_v0_1'
MEMBER='Holybro Pixhawk/rawdata/log_86_2025-8-22-12-18-38.ulg'


def main():
    if OUT.exists():raise RuntimeError('Refusing raw-clock evidence overwrite')
    freeze=json.loads((ROOT/'00_admin/ulog_raw_clock_freeze_v0_1.json').read_text())
    for name,digest in freeze['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    OUT.mkdir(parents=True)
    (OUT/'config_before_raw_access.json').write_text(json.dumps(dict(date='2026-12-02',freeze=freeze,member=MEMBER,
        cap_bytes=8388608,new_models_fitted=0),indent=2))
    file=next(f for f in json.loads((ROOT/'01_sources/artifact_metadata/S21_fixedwing_record.json').read_text())['files'] if f['key']=='Holybro Pixhawk.zip')
    remote=CachedRanges(file);raw=bytearray();result=dict(date='2026-12-02',member=MEMBER,acquired=False,parsed=False,
        whole_member_crc_verified=False,whole_archive_checksum_verified=False)
    try:
        with zipfile.ZipFile(remote) as archive:
            info=archive.getinfo(MEMBER);result.update(declared_member_bytes=info.file_size,declared_crc32=f'{info.CRC:08x}')
            with archive.open(info) as stream:
                for i in range(4):
                    chunk=stream.read(2097152)
                    if not chunk:break
                    raw.extend(chunk);print(f'Acquired raw prefix: {len(raw)} bytes',flush=True)
        cache=CACHE/'part38_log86_prefix.bin';cache.parent.mkdir(parents=True,exist_ok=True);cache.write_bytes(raw)
        result.update(acquired=True,prefix_bytes=len(raw),local_prefix=str(cache.relative_to(ROOT.parent)),prefix_sha256=hashlib.sha256(raw).hexdigest())
        parsed=parse_prefix(bytes(raw));(OUT/'parsed_timestamp_metadata.json').write_text(json.dumps(parsed,indent=2))
        with (ROOT/'04_data/idfds_content_audit_v0_1/source_members/lap_032_vehicle_status.csv').open(newline='',encoding='utf-8-sig') as f:
            reader=csv.DictReader(f);anchors=[int(next(reader)['timestamp']) for _ in range(2)]
        matches={str(a):[r for r in parsed['vehicle_status_timestamps'] if r['timestamp_integer']==a] for a in anchors}
        values=[r['timestamp_integer'] for r in parsed['vehicle_status_timestamps']]
        adjacent=any(values[i:i+2]==anchors for i in range(len(values)-1))
        result.update(parsed=True,format_version=parsed['format_version'],complete_frames=parsed['complete_frames'],
            vehicle_status_timestamps=len(values),anchors=anchors,anchor_matches=matches,anchors_adjacent=adjacent,
            interpretation='Raw prefix/layout/value evidence only; original ULog unit from archived PX4 specification. Export conversion code and all-channel correspondence remain unverified.')
    except Exception as error:
        result['error']=f'{type(error).__name__}: {error}'
        if raw:
            cache=CACHE/'part38_log86_partial_prefix.bin';cache.parent.mkdir(parents=True,exist_ok=True);cache.write_bytes(raw)
            result.update(partial_prefix_bytes=len(raw),local_partial_prefix=str(cache.relative_to(ROOT.parent)),partial_prefix_sha256=hashlib.sha256(raw).hexdigest())
    result['ranges']=remote.requests
    (OUT/'result.json').write_text(json.dumps(result,indent=2))
    print(json.dumps({k:v for k,v in result.items() if k!='ranges'},indent=2))


if __name__=='__main__':main()
