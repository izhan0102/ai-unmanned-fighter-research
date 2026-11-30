"""Replay authored candidates through the unchanged validator; no model inference."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

from metadata_validation import inspect_response
from pilot_scoring import score_one

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '04_data/validator_probes_v0_1'
OUT = ROOT / '06_experiments/results/validator_probes_v0_1'


def main():
    if OUT.exists():
        raise RuntimeError('Probe run exists; use a new version instead of overwriting')
    cases = [json.loads(line) for line in (DATA / 'probe_cases.jsonl').read_text(encoding='utf-8').splitlines()]
    assert len({case['probe_id'] for case in cases}) == len(cases)
    OUT.mkdir(parents=True)
    paths = [DATA / 'probe_cases.jsonl', Path(__file__), ROOT / '00_admin/validator_probe_protocol_v0_1.md']
    snapshot = OUT / 'source_snapshot'
    snapshot.mkdir()
    for name in ['metadata_parser.py', 'metadata_validation.py', 'pilot_scoring.py']:
        path = Path(__file__).with_name(name)
        paths.append(path)
        (snapshot / name).write_bytes(path.read_bytes())
    hashes = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    (OUT / 'config_before_run.json').write_text(json.dumps({'new_model_inference': False,
        'output_repair': False, 'scope': 'White-box targeted development probes with authored candidates',
        'source_sha256': hashes}, indent=2), encoding='utf-8')
    replay = []
    for case in cases:
        for name, candidate in case['candidate_outputs'].items():
            raw = json.dumps(candidate)
            try:
                result = inspect_response(case['instruction'], raw)
            except Exception as error:
                result = {'decision': 'diagnostic_runtime_error', 'check': 'unexpected_exception',
                          'error': f'{type(error).__name__}: {error}'}
            replay.append({'probe_id': case['probe_id'], 'family': case['family'], 'scope': case['scope'],
                           'candidate_id': name, 'instruction': case['instruction'],
                           'candidate_output': candidate, 'validator': result})
    # Reference comparison is separate from validator execution and excludes boundaries.
    by_id = {case['probe_id']: case for case in cases}
    for row in replay:
        expected = by_id[row['probe_id']]['provisional_expected']
        row['provisional_expected'] = expected
        row['rationale'] = by_id[row['probe_id']]['rationale']
        correct = None if expected is None else score_one(json.dumps(row['candidate_output']), expected)['semantic_correct']
        row['reference_correct'] = correct
        row['false_agreement_under_provisional_reference'] = correct is False and row['validator']['decision'] == 'agrees_with_baseline'
        row['false_flag_under_provisional_reference'] = correct is True and row['validator']['decision'] == 'flag'
    labelled = [row for row in replay if row['reference_correct'] is not None]
    boundaries = [row for row in replay if row['reference_correct'] is None]
    summary = {'scope': 'Targeted development diagnostic; authored candidates; not model error rates or unseen evaluation',
               'source_cases': len(cases), 'candidate_responses': len(replay),
               'labelled_source_cases': sum(case['provisional_expected'] is not None for case in cases),
               'boundary_source_cases': sum(case['provisional_expected'] is None for case in cases),
               'labelled_candidates': len(labelled), 'boundary_candidates': len(boundaries),
               'all_decisions': dict(Counter(row['validator']['decision'] for row in replay)),
               'labelled_correct_candidates': sum(row['reference_correct'] for row in labelled),
               'labelled_incorrect_candidates': sum(not row['reference_correct'] for row in labelled),
               'false_agreements': sum(row['false_agreement_under_provisional_reference'] for row in labelled),
               'false_flags': sum(row['false_flag_under_provisional_reference'] for row in labelled),
               'labelled_unresolved': sum(row['validator']['decision'] == 'unresolved' for row in labelled),
               'boundary_decisions': dict(Counter(row['validator']['decision'] for row in boundaries)),
               'runtime_errors': sum(row['validator']['decision'] == 'diagnostic_runtime_error' for row in replay),
               'false_agreement_probe_ids': sorted({row['probe_id'] for row in labelled if row['false_agreement_under_provisional_reference']}),
               'false_flag_probe_ids': sorted({row['probe_id'] for row in labelled if row['false_flag_under_provisional_reference']})}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    (OUT / 'case_audit.json').write_text(json.dumps(replay, indent=2, ensure_ascii=False), encoding='utf-8')
    flat = [{'probe_id': row['probe_id'], 'candidate_id': row['candidate_id'], 'scope': row['scope'],
             'reference_correct': row['reference_correct'], 'validator_decision': row['validator']['decision'],
             'validator_check': row['validator']['check'],
             'false_agreement': row['false_agreement_under_provisional_reference'],
             'false_flag': row['false_flag_under_provisional_reference']} for row in replay]
    with (OUT / 'case_audit.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
