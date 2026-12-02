"""Recheck source bytes and saved recording-envelope aggregates independently."""
from pathlib import Path
from collections import Counter
import csv
import gzip
import hashlib
import json
import zlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '06_experiments/results/alfa_content_fingerprints_v0_1'

def load(role):
    counter = Counter(); times = []; identities = set()
    with gzip.open(OUT / f'{role}_fingerprints.csv.gz', 'rt', encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            timestamp = int(row['timestamp_ns']); length = int(row['payload_bytes'])
            assert timestamp >= 0 and length >= 0
            assert len(row['payload_sha256']) == 64 and set(row['payload_sha256']) <= set('0123456789abcdef')
            key = (row['topic'], row['msgtype'], row['type_digest'], timestamp, row['payload_sha256'], length)
            counter[key] += 1; times.append(timestamp); identities.add(key[:3])
    return counter, times, identities

def main():
    report = ROOT / '07_logs/part_44_content_checks.json'
    assert not report.exists(), 'Refusing check-report replacement'
    acquisition = json.loads((ROOT / '04_data/alfa_content_case_v0_1/acquisition.json').read_text(encoding='utf-8'))
    assert acquisition['success'] and acquisition['requested_bytes'] <= acquisition['cap_bytes']
    verified = []
    for member in acquisition['members']:
        path = ROOT.parent / member['local_path']; digest = hashlib.sha256(); crc = 0; count = 0
        with path.open('rb') as stream:
            while block := stream.read(1_048_576):
                count += len(block); crc = zlib.crc32(block, crc); digest.update(block)
        assert count == member['bytes'] and f'{crc:08x}' == member['crc32'] and digest.hexdigest() == member['sha256']
        verified.append(member['member'])
    result = json.loads((OUT / 'result.json').read_text(encoding='utf-8'))
    config = json.loads((OUT / 'config_before_scan.json').read_text(encoding='utf-8'))
    assert hashlib.sha256((ROOT / '06_experiments/alfa_content_fingerprints_v0_1.py').read_bytes()).hexdigest() == config['script_sha256']
    raw, raw_times, raw_ids = load('raw'); counters = {}
    for summary in result['recordings']:
        role = summary['role']
        data, times, identities = (raw, raw_times, raw_ids) if role == 'raw' else load(role)
        assert len(times) == summary['message_count'] == summary['reader_declared_message_count']
        assert len(data) == summary['unique_fingerprints']
        assert min(times) == summary['first_receive_timestamp_ns'] and max(times) == summary['last_receive_timestamp_ns']
        assert max(times) - min(times) == summary['elapsed_receive_ns']
        if role == 'raw':
            continue
        comparable = Counter({key: n for key, n in data.items() if key[:3] in raw_ids})
        counters[role] = comparable
        actual = next(r for r in result['comparisons'] if r['cut'] == role)
        matched = sum(min(n, raw[key]) for key, n in comparable.items())
        assert sum(comparable.values()) == actual['comparable_messages'] == actual['match_fraction_denominator']
        assert matched == actual['exact_raw_matches'] == actual['match_fraction_numerator']
        assert sum(comparable.values()) - matched == actual['missing_comparable_messages']
        assert len(times) - sum(comparable.values()) == actual['messages_on_raw_absent_identities']
        for witness in json.loads((OUT / f'{role}_witnesses.json').read_text(encoding='utf-8')):
            key = tuple(witness[x] for x in ['topic', 'msgtype', 'type_digest', 'timestamp_ns', 'payload_sha256', 'payload_bytes'])
            assert comparable[key] == witness['processed_occurrences'] and raw[key] == witness['raw_occurrences']
    shared = sum(min(n, counters['cut_2'][key]) for key, n in counters['cut_1'].items())
    assert shared == result['sibling_comparable_message_multiset_intersection']
    checks = {'date': '2026-12-02', 'complete_source_members_crc_sha_reverified': verified,
              'all_saved_fingerprint_rows_reaggregated': True, 'integer_time_endpoints_checked': True,
              'both_containment_endpoints_reproduced': True, 'witness_counts_checked': True,
              'sibling_intersection_reproduced': shared, 'script_hash_bound_to_config': True,
              'limits': 'Independent saved-data aggregation and source-byte integrity checks; message decoding still relies on the same pinned rosbags reader. No independent second ROS parser or physical-state validation.'}
    report.write_text(json.dumps(checks, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(checks, indent=2))

if __name__ == '__main__':
    main()
