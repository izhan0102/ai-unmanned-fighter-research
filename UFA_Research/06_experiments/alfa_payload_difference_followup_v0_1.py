"""Exploratory byte correspondence only; no interpretation of aircraft state."""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / '.local_runtime/rosbagsdeps'))
from rosbags.rosbag1 import Reader

OUT = ROOT / '06_experiments/results/alfa_payload_followup_v0_1'
TOPIC = '/mavros/state'

def scan(path):
    messages = defaultdict(list)
    with Reader(path) as reader:
        connections = [c for c in reader.connections if c.topic == TOPIC]
        assert connections, 'Expected diagnostic topic absent'
        for connection, timestamp, payload in reader.messages(connections=connections):
            messages[(connection.topic, connection.msgtype, connection.digest, timestamp)].append(bytes(payload))
    return messages

def main():
    assert not OUT.exists(), 'Refusing follow-up replacement'
    OUT.mkdir(parents=True)
    protocol = ROOT / '00_admin/alfa_payload_followup_protocol_v0_1.md'
    config = {'date': '2026-12-02', 'exploratory_after_primary_result': True, 'topic': TOPIC,
              'protocol_sha256': hashlib.sha256(protocol.read_bytes()).hexdigest(),
              'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'primary_result_sha256': hashlib.sha256((ROOT / '06_experiments/results/alfa_content_fingerprints_v0_1/result.json').read_bytes()).hexdigest()}
    (OUT / 'config_before_followup.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    acquisition = json.loads((ROOT / '04_data/alfa_content_case_v0_1/acquisition.json').read_text(encoding='utf-8'))
    members = {Path(m['local_path']).stem: ROOT.parent / m['local_path'] for m in acquisition['members']}
    raw = scan(members['raw']); rows = []
    for role in ['cut_1', 'cut_2']:
        for key, payloads in scan(members[role]).items():
            for payload in payloads:
                candidates = raw.get(key, [])
                row = {'cut': role, 'timestamp_ns': key[3], 'raw_counterparts_at_exact_envelope': len(candidates),
                       'processed_payload_sha256': hashlib.sha256(payload).hexdigest(), 'processed_payload_bytes': len(payload),
                       'raw_payload_sha256': '', 'raw_payload_bytes': '', 'equal_payload': '',
                       'first_12_bytes_equal': '', 'differing_offsets_json': ''}
                if len(candidates) == 1:
                    other = candidates[0]
                    offsets = [i for i in range(max(len(payload), len(other)))
                               if i >= len(payload) or i >= len(other) or payload[i] != other[i]]
                    row.update(raw_payload_sha256=hashlib.sha256(other).hexdigest(), raw_payload_bytes=len(other),
                               equal_payload=payload == other, first_12_bytes_equal=payload[:12] == other[:12],
                               differing_offsets_json=json.dumps(offsets))
                rows.append(row)
    with (OUT / 'opaque_payload_differences.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    summary = {'date': '2026-12-02', 'exploratory': True, 'topic': TOPIC, 'cuts': [],
               'scope': 'Exact receive-envelope matching and byte offsets only. No state-field meaning or exporter intent inferred. Original primary endpoint unchanged.'}
    for role in ['cut_1', 'cut_2']:
        selected = [r for r in rows if r['cut'] == role]
        summary['cuts'].append({'cut': role, 'messages': len(selected),
            'unique_exact_envelope_counterparts': sum(r['raw_counterparts_at_exact_envelope'] == 1 for r in selected),
            'equal_payloads': sum(r['equal_payload'] is True for r in selected),
            'same_payload_length': sum(r['processed_payload_bytes'] == r['raw_payload_bytes'] for r in selected),
            'first_12_bytes_equal': sum(r['first_12_bytes_equal'] is True for r in selected),
            'difference_offset_patterns': dict(Counter(r['differing_offsets_json'] for r in selected))})
    (OUT / 'result.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
