"""Validate exploratory byte-offset evidence against the retained source members."""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / '.local_runtime/rosbagsdeps'))
from rosbags.rosbag1 import Reader

def topic_records(path):
    records = defaultdict(list)
    with Reader(path) as reader:
        selected = [c for c in reader.connections if c.topic == '/mavros/state']
        for connection, time, data in reader.messages(connections=selected):
            records[(connection.msgtype, connection.digest, time)].append(bytes(data))
    return records

def main():
    out = ROOT / '06_experiments/results/alfa_payload_followup_v0_1'
    destination = ROOT / '07_logs/part_45_payload_checks.json'
    assert not destination.exists()
    config = json.loads((out / 'config_before_followup.json').read_text())
    primary = ROOT / '06_experiments/results/alfa_content_fingerprints_v0_1/result.json'
    assert hashlib.sha256(primary.read_bytes()).hexdigest() == config['primary_result_sha256']
    acquisition = json.loads((ROOT / '04_data/alfa_content_case_v0_1/acquisition.json').read_text())
    paths = {Path(r['local_path']).stem: ROOT.parent / r['local_path'] for r in acquisition['members']}
    raw = topic_records(paths['raw'])
    with (out / 'opaque_payload_differences.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    totals = Counter()
    for role in ['cut_1', 'cut_2']:
        messages = topic_records(paths[role])
        selected_rows = [r for r in rows if r['cut'] == role]
        assert len(selected_rows) == sum(len(v) for v in messages.values())
        for row in selected_rows:
            timestamp = int(row['timestamp_ns'])
            keys = [key for key in messages if key[2] == timestamp]
            assert len(keys) == 1
            key = keys[0]; assert len(messages[key]) == len(raw[key]) == 1
            a, b = messages[key][0], raw[key][0]
            assert hashlib.sha256(a).hexdigest() == row['processed_payload_sha256']
            assert hashlib.sha256(b).hexdigest() == row['raw_payload_sha256']
            assert len(a) == int(row['processed_payload_bytes']) == len(b) == int(row['raw_payload_bytes'])
            assert a[:12] == b[:12]
            offsets = [i for i, (left, right) in enumerate(zip(a, b)) if left != right]
            assert offsets == json.loads(row['differing_offsets_json']) == [17, 18]
            totals[role] += 1
    assert dict(totals) == {'cut_1': 133, 'cut_2': 89}
    result = {'date': '2026-12-02', 'source_payload_pairs_reread_and_checked': dict(totals),
              'unique_exact_receive_envelope_counterparts': True, 'equal_lengths_checked': True,
              'only_differing_byte_offsets_zero_based': [17, 18], 'first_12_bytes_equal': True,
              'original_primary_result_hash_preserved': True,
              'limits': 'Opaque byte comparison only; no field semantics, author intent or independent second ROS parser.'}
    destination.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2))

if __name__ == '__main__':
    main()
