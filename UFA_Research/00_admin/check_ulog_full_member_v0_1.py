"""Independent integrity/frame checks plus complete topic timestamp comparison."""
from pathlib import Path
import csv,hashlib,json,struct,subprocess,sys,zlib
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'04_data/ulog_full_member_v0_1'


def main():
    result=json.loads((OUT/'result.json').read_text());assert result['acquired'] and result['parsed']
    config=json.loads((OUT/'config_before_full_member.json').read_text())
    for name,digest in config['freeze']['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    path=ROOT.parent/result['local_source'];sha=hashlib.sha256();crc=0;size=0
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''):
            size+=len(block);sha.update(block);crc=zlib.crc32(block,crc)
    assert size==result['member_bytes']==145631608
    assert sha.hexdigest()==result['sha256'] and f'{crc:08x}'==result['expected_crc32']=='f1823b9b'
    prefix=json.loads((ROOT/'04_data/ulog_raw_clock_probe_v0_1/result.json').read_text())
    with path.open('rb') as f:assert hashlib.sha256(f.read(8388608)).hexdigest()==prefix['prefix_sha256']
    parsed=json.loads((OUT/'parsed_timestamp_metadata.json').read_text())
    # Separate sequential buffered-file implementation; read only frame metadata
    # and the verified timestamp field for this topic/instance.
    active={};definition=None;expected=[];frames=0;incomplete=False
    with path.open('rb') as f:
        header=f.read(16);assert header[:8]==b'ULog\x01\x12\x35\x01'
        while True:
            position=f.tell();head=f.read(3)
            if not head:break
            if len(head)!=3:incomplete=True;break
            length=int.from_bytes(head[:2],'little');kind=head[2:3];payload=f.read(length)
            if len(payload)!=length:incomplete=True;break
            frames+=1
            if kind==b'F' and payload.startswith(b'vehicle_status:'):
                definition=payload.decode().split(':',1)[1];assert definition.split(';')[0]=='uint64_t timestamp'
            elif kind==b'A':
                active[int.from_bytes(payload[1:3],'little')]=(payload[3:].decode(),payload[0])
            elif kind==b'R':active.pop(int.from_bytes(payload,'little'),None)
            elif kind==b'D':
                msgid=int.from_bytes(payload[:2],'little')
                if active.get(msgid)==('vehicle_status',0):
                    assert definition and len(payload)>=10
                    expected.append(dict(frame_offset=position,timestamp_integer=int.from_bytes(payload[2:10],'little'),msg_id=msgid))
    assert expected==parsed['vehicle_status_timestamps'] and frames==parsed['complete_frames'] and incomplete==parsed['partial_final_frame']
    with (ROOT/'04_data/idfds_content_audit_v0_1/source_members/lap_032_vehicle_status.csv').open(newline='',encoding='utf-8-sig') as f:
        csv_times=[int(r['timestamp']) for r in csv.DictReader(f)]
    values=[r['timestamp_integer'] for r in expected]
    value_set=set(values)
    all_present=all(v in value_set for v in csv_times)
    starts=[i for i,v in enumerate(values) if v==csv_times[0] and values[i:i+len(csv_times)]==csv_times]
    contiguous=bool(starts)
    for anchor,matches in result['anchor_matches'].items():
        assert matches==[r for r in expected if r['timestamp_integer']==int(anchor)]
        with path.open('rb') as f:
            for witness in matches:
                f.seek(witness['frame_offset']);head=f.read(3);payload=f.read(int.from_bytes(head[:2],'little'))
                assert head[2:3]==b'D' and int.from_bytes(payload[:2],'little')==witness['msg_id']
                assert int.from_bytes(payload[2:10],'little')==int(anchor)
    tests=subprocess.run([sys.executable,'-m','unittest','test_ulog_timestamp_probe_v0_1'],cwd=ROOT/'06_experiments',capture_output=True,text=True)
    assert tests.returncode==0,tests.stderr
    report=dict(date='2026-12-02',passed=True,whole_member_sha256_verified=True,whole_member_crc_verified=True,
        prefix_matches_first_8MiB=True,frame_count=frames,vehicle_status_timestamps_checked=len(expected),
        original_two_anchor_matches={k:len(v) for k,v in result['anchor_matches'].items()},
        additional_complete_csv_timestamp_check=dict(rows=len(csv_times),all_present=all_present,contiguous=contiguous,start_indices=starts,
            note='Additional completeness verification of the existing full topic sample; original frozen endpoint was the first two anchors.'),
        tests=tests.stderr,raw_byte_witnesses_verified=True,
        limits='No sensor/state/control values interpreted. Exact timestamp matching is not complete channel lineage, physical-flight independence or exporter-code attribution.')
    (ROOT/'07_logs/part_38_raw_clock_checks.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
