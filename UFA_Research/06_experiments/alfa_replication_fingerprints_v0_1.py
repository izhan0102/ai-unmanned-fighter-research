"""Replicate the frozen provenance comparison on a cost-selected second case."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import sys
import time
import alfa_content_fingerprints_v0_1 as base
import alfa_payload_difference_followup_v0_1 as followup

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '06_experiments/results/alfa_replication_fingerprints_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    assert not OUT.exists(), 'Refusing replication replacement'
    acquisition_path = ROOT / '04_data/alfa_replication_case_v0_1/acquisition.json'
    acquisition = json.loads(acquisition_path.read_text(encoding='utf-8'))
    assert acquisition['success']
    OUT.mkdir(parents=True)
    config = {'date': '2026-12-02', 'protocol_sha256': sha(ROOT / '00_admin/alfa_replication_protocol_v0_1.md'),
              'acquisition_sha256': sha(acquisition_path), 'driver_sha256': sha(Path(__file__)),
              'unchanged_scan_helper_sha256': sha(Path(base.__file__)),
              'unchanged_followup_reader_helper_sha256': sha(Path(followup.__file__)),
              'comparison': 'Unchanged exact envelope/payload multiset containment; no time shifts or topic exclusions',
              'state_byte_pattern_hypothesis_prespecified': [17, 18], 'new_model_fits': 0}
    (OUT / 'config_before_scan.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    base.OUT = OUT
    members = {m['role']: m for m in acquisition['members']}
    started = time.perf_counter()
    raw, raw_ids, _, raw_summary = base.scan(members['raw'], 'raw')
    summaries = [raw_summary]; comparisons = []; diagnostics = []; counters = []
    for role in sorted(r for r in members if r != 'raw'):
        cut, identities, counts, summary = base.scan(members[role], role)
        summaries.append(summary)
        comparable = Counter({key: n for key, n in cut.items() if key[:3] in raw_ids})
        counters.append(comparable); matched = sum((comparable & raw).values()); missing = comparable - raw
        comparisons.append({'cut': role, 'all_messages': sum(cut.values()), 'comparable_messages': sum(comparable.values()),
                            'exact_raw_matches': matched, 'missing_comparable_messages': sum(missing.values()),
                            'messages_on_raw_absent_identities': sum(cut.values()) - sum(comparable.values())})
        for identity in sorted(identities):
            diagnostics.append({'cut': role, 'topic': identity[0], 'msgtype': identity[1], 'type_digest': identity[2],
                                'messages': counts[identity], 'identity_present_in_raw': identity in raw_ids,
                                'missing_comparable_messages': sum(n for key, n in missing.items() if key[:3] == identity)})
    result = {'date': '2026-12-02', 'recordings': summaries, 'comparisons': comparisons,
              'sibling_comparable_message_multiset_intersection': sum((counters[0] & counters[1]).values()),
              'elapsed_wall_seconds': time.perf_counter() - started,
              'scope': 'One additional cost-selected recording, two cuts, opaque content correspondence only; no detector or physical-flight independence.'}
    (OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    with (OUT / 'connection_diagnostics.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(diagnostics[0])); writer.writeheader(); writer.writerows(diagnostics)
    # The primary result is saved before the prespecified byte-pattern check.
    pattern = {'date': '2026-12-02', 'prespecified_replication_of_first_case': True, 'cuts': [],
               'scope': 'Exact receive envelopes and opaque byte differences; field semantics and exporter intent unexamined.'}
    try:
        raw_state = followup.scan(ROOT.parent / members['raw']['local_path'])
        pairs = []
        for role in sorted(r for r in members if r != 'raw'):
            counts = Counter(); offsets = Counter()
            for key, payloads in followup.scan(ROOT.parent / members[role]['local_path']).items():
                for payload in payloads:
                    counts['messages'] += 1; candidates = raw_state.get(key, [])
                    row = {'cut': role, 'timestamp_ns': key[3], 'raw_counterpart_count': len(candidates),
                           'processed_sha256': hashlib.sha256(payload).hexdigest(), 'raw_sha256': '',
                           'same_length': '', 'first_12_bytes_equal': '', 'differing_offsets_json': ''}
                    if len(candidates) == 1:
                        other = candidates[0]; counts['unique_exact_envelope_counterparts'] += 1
                        same = len(payload) == len(other); first = payload[:12] == other[:12]
                        differing = [i for i in range(max(len(payload), len(other))) if i >= len(payload) or i >= len(other) or payload[i] != other[i]]
                        counts['same_length'] += same; counts['first_12_bytes_equal'] += first
                        counts['equal_payloads'] += payload == other
                        offsets[json.dumps(differing)] += 1
                        row.update(raw_sha256=hashlib.sha256(other).hexdigest(), same_length=same,
                                   first_12_bytes_equal=first, differing_offsets_json=json.dumps(differing))
                    pairs.append(row)
            pattern['cuts'].append({'cut': role, **dict(counts), 'difference_offset_patterns': dict(offsets)})
        with (OUT / 'state_pattern_pairs.csv').open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(pairs[0])); writer.writeheader(); writer.writerows(pairs)
        pattern['completed'] = True
    except Exception as error:
        pattern.update(completed=False, error=f'{type(error).__name__}: {error}')
    (OUT / 'state_pattern_replication.json').write_text(json.dumps(pattern, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'comparisons': comparisons, 'sibling_intersection': result['sibling_comparable_message_multiset_intersection'],
                      'state_pattern_replication': pattern}, indent=2))

if __name__ == '__main__':
    main()
