"""Passive recording provenance via timestamp and opaque message fingerprints."""
from pathlib import Path
from collections import Counter
import csv
import gzip
import hashlib
from importlib.metadata import version
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / '.local_runtime/rosbagsdeps'))
from rosbags.rosbag1 import Reader

OUT = ROOT / '06_experiments/results/alfa_content_fingerprints_v0_1'
FIELDS = ['topic', 'msgtype', 'type_digest', 'timestamp_ns', 'payload_sha256', 'payload_bytes']

def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1_048_576):
            digest.update(block)
    return digest.hexdigest()

def scan(member, role):
    path = ROOT.parent / member['local_path']
    assert path.stat().st_size == member['bytes'] and sha(path) == member['sha256']
    counter = Counter(); identities = set(); per_identity = Counter(); first = None; last = None
    with Reader(path) as reader, gzip.open(OUT / f'{role}_fingerprints.csv.gz', 'wt', encoding='utf-8', newline='') as sink:
        writer = csv.writer(sink); writer.writerow(FIELDS)
        metadata = [{'id': c.id, 'topic': c.topic, 'msgtype': c.msgtype,
                     'type_digest': c.digest, 'declared_message_count': c.msgcount} for c in reader.connections]
        for connection, timestamp, payload in reader.messages():
            identity = (connection.topic, connection.msgtype, connection.digest)
            identities.add(identity); per_identity[identity] += 1
            row = identity + (timestamp, hashlib.sha256(payload).hexdigest(), len(payload))
            counter[row] += 1; writer.writerow(row)
            first = timestamp if first is None else min(first, timestamp)
            last = timestamp if last is None else max(last, timestamp)
        summary = {'role': role, 'member_sha256': member['sha256'], 'message_count': sum(counter.values()),
                   'unique_fingerprints': len(counter), 'first_receive_timestamp_ns': first,
                   'last_receive_timestamp_ns': last, 'elapsed_receive_ns': last - first if first is not None else None,
                   'reader_declared_message_count': reader.message_count,
                   'connections': metadata}
        assert summary['message_count'] == reader.message_count
    return counter, identities, per_identity, summary

def main():
    assert not OUT.exists(), 'Refusing result replacement'
    acquisition = ROOT / '04_data/alfa_content_case_v0_1/acquisition.json'
    source = json.loads(acquisition.read_text(encoding='utf-8'))
    assert source['success'] and len(source['members']) == 3
    OUT.mkdir(parents=True)
    config = {'date': '2026-12-02', 'protocol_sha256': sha(ROOT / '00_admin/alfa_content_correspondence_protocol_v0_1.md'),
              'acquisition_sha256': sha(acquisition), 'script_sha256': sha(Path(__file__)),
              'packages': {name: version(name) for name in ['rosbags', 'numpy', 'lz4', 'apsw', 'ruamel.yaml']},
              'fingerprint_fields': FIELDS, 'comparison': 'Exact multiset containment; no time shifts or payload decoding',
              'new_model_fits': 0}
    (OUT / 'config_before_scan.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    started = time.perf_counter()
    members = {Path(m['local_path']).stem: m for m in source['members']}
    raw, raw_ids, _, raw_summary = scan(members['raw'], 'raw')
    summaries = [raw_summary]; comparable_cuts = []; results = []; diagnostics = []
    for role in ['cut_1', 'cut_2']:
        cut, ids, counts, summary = scan(members[role], role); summaries.append(summary)
        comparable = Counter({key: count for key, count in cut.items() if key[:3] in raw_ids})
        added = sum(count for key, count in cut.items() if key[:3] not in raw_ids)
        matched = sum((comparable & raw).values()); missing = comparable - raw
        comparable_cuts.append(comparable)
        results.append({'cut': role, 'all_messages': sum(cut.values()),
                        'comparable_messages': sum(comparable.values()), 'exact_raw_matches': matched,
                        'missing_comparable_messages': sum(missing.values()),
                        'messages_on_raw_absent_identities': added,
                        'match_fraction_numerator': matched, 'match_fraction_denominator': sum(comparable.values())})
        for identity in sorted(ids):
            missing_count = sum(n for key, n in missing.items() if key[:3] == identity)
            diagnostics.append({'cut': role, 'topic': identity[0], 'msgtype': identity[1], 'type_digest': identity[2],
                                'messages': counts[identity], 'identity_present_in_raw': identity in raw_ids,
                                'missing_comparable_messages': missing_count})
        witnesses = [dict(zip(FIELDS, key)) | {'processed_occurrences': count, 'raw_occurrences': raw[key]}
                     for key, count in list(comparable.items())[:5]]
        (OUT / f'{role}_witnesses.json').write_text(json.dumps(witnesses, indent=2) + '\n', encoding='utf-8')
    with (OUT / 'connection_diagnostics.csv').open('w', encoding='utf-8', newline='') as sink:
        writer = csv.DictWriter(sink, fieldnames=list(diagnostics[0])); writer.writeheader(); writer.writerows(diagnostics)
    overlap = sum((comparable_cuts[0] & comparable_cuts[1]).values())
    result = {'date': '2026-12-02', 'recordings': summaries, 'comparisons': results,
              'sibling_comparable_message_multiset_intersection': overlap,
              'elapsed_wall_seconds': time.perf_counter() - started,
              'scope': 'One raw member and two cuts; exact opaque payload/time provenance only. No physical-flight independence, benchmark leakage, detector performance or novelty established.'}
    (OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'comparisons': results, 'sibling_intersection': overlap,
                      'wall_seconds': result['elapsed_wall_seconds']}, indent=2))

if __name__ == '__main__':
    main()
