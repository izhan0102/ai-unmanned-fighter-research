"""Recheck saved second-case counts, source bytes and prespecified byte pattern."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import sys
import zlib

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '06_experiments'))
import check_alfa_content_fingerprints_v0_1 as checker
import alfa_payload_difference_followup_v0_1 as followup

OUT = ROOT / '06_experiments/results/alfa_replication_fingerprints_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    target = ROOT / '07_logs/part_46_replication_checks.json'
    assert not target.exists()
    a = json.loads((ROOT / '04_data/alfa_replication_case_v0_1/acquisition.json').read_text(encoding='utf-8'))
    assert a['success'] and a['requested_bytes'] <= a['cap_bytes']
    for member in a['members']:
        path = ROOT.parent / member['local_path']; h = hashlib.sha256(); crc = 0; n = 0
        with path.open('rb') as stream:
            while block := stream.read(1_048_576):
                h.update(block); crc = zlib.crc32(block, crc); n += len(block)
        assert h.hexdigest() == member['sha256'] and f'{crc:08x}' == member['crc32'] and n == member['bytes']
    config = json.loads((OUT / 'config_before_scan.json').read_text())
    assert sha(ROOT / '06_experiments/alfa_replication_fingerprints_v0_1.py') == config['driver_sha256']
    assert sha(ROOT / '06_experiments/alfa_content_fingerprints_v0_1.py') == config['unchanged_scan_helper_sha256']
    checker.OUT = OUT
    raw, times, raw_ids = checker.load('raw')
    result = json.loads((OUT / 'result.json').read_text()); counters = {}; count = 0
    for summary in result['recordings']:
        role = summary['role']; data, t, identities = (raw, times, raw_ids) if role == 'raw' else checker.load(role)
        assert len(t) == summary['message_count'] == summary['reader_declared_message_count']
        assert len(data) == summary['unique_fingerprints'] and min(t) == summary['first_receive_timestamp_ns'] and max(t) == summary['last_receive_timestamp_ns']
        assert max(t) - min(t) == summary['elapsed_receive_ns']; count += len(t)
        if role == 'raw':
            continue
        comparable = Counter({k: n for k, n in data.items() if k[:3] in raw_ids}); counters[role] = comparable
        expected = next(r for r in result['comparisons'] if r['cut'] == role)
        match = sum(min(n, raw[k]) for k, n in comparable.items())
        assert sum(comparable.values()) == expected['comparable_messages'] and match == expected['exact_raw_matches']
        assert sum(comparable.values()) - match == expected['missing_comparable_messages']
        assert len(t) - sum(comparable.values()) == expected['messages_on_raw_absent_identities']
    assert sum((counters['cut_1'] & counters['cut_2']).values()) == result['sibling_comparable_message_multiset_intersection']
    paths = {m['role']: ROOT.parent / m['local_path'] for m in a['members']}
    raw_state = followup.scan(paths['raw'])
    with (OUT / 'state_pattern_pairs.csv').open(encoding='utf-8', newline='') as stream:
        pairs = list(csv.DictReader(stream))
    pair_counts = Counter()
    for role in ['cut_1', 'cut_2']:
        cut = followup.scan(paths[role]); selected = [r for r in pairs if r['cut'] == role]
        assert len(selected) == sum(len(v) for v in cut.values())
        for row in selected:
            keys = [k for k in cut if k[3] == int(row['timestamp_ns'])]; assert len(keys) == 1
            key = keys[0]; assert len(cut[key]) == len(raw_state[key]) == 1
            left, right = cut[key][0], raw_state[key][0]
            assert hashlib.sha256(left).hexdigest() == row['processed_sha256'] and hashlib.sha256(right).hexdigest() == row['raw_sha256']
            assert len(left) == len(right) and left[:12] == right[:12]
            assert [i for i, (x, y) in enumerate(zip(left, right)) if x != y] == json.loads(row['differing_offsets_json']) == [17, 18]
            pair_counts[role] += 1
    assert dict(pair_counts) == {'cut_1': 115, 'cut_2': 63}
    report = {'date': '2026-12-02', 'source_members_crc_sha_reverified': 3, 'saved_fingerprint_rows_reaggregated': count,
              'exact_match_denominators_and_time_endpoints_verified': True, 'sibling_intersection_verified': True,
              'direct_source_payload_pairs_rechecked': dict(pair_counts), 'prespecified_offset_pattern_reproduced': [17, 18],
              'unchanged_scan_helper_hash_verified': True, 'limits': 'Independent aggregation and byte checks, same pinned ROS reader. Two selected source cases are not population or physical-flight independence evidence.'}
    target.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
