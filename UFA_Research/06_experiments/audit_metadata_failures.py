"""Replay saved JSON-only outputs through a bounded validator; no new inference."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

from metadata_validation import inspect_response
from pilot_scoring import score_one, strict_json

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '04_data/development_pilot_v0_1'
SAVED = ROOT / '06_experiments/results/qwen06b_json_development_v0_1'
OUT = ROOT / '06_experiments/results/metadata_validation_development_v0_1'


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def main():
    if OUT.exists():
        raise RuntimeError('Audit already exists; choose a new version rather than overwrite evidence')
    inputs = {row['example_id']: row for row in rows(DATA / 'inputs.jsonl')}
    predictions = rows(SAVED / 'predictions.jsonl')
    assert len(predictions) == len(inputs) == 36
    assert len({row['example_id'] for row in predictions}) == 36
    # Complete validator replay before loading reference answers for evaluation.
    checked = []
    for row in predictions:
        check = inspect_response(inputs[row['example_id']]['instruction'], row['raw_output'])
        if row['error']:
            check = {'decision': 'unresolved', 'check': 'saved_runtime_failure', 'differences': []}
        checked.append((row, check))
    references = {row['example_id']: row for row in rows(DATA / 'references.jsonl')}
    audit = []
    for prediction, check in checked:
        identifier = prediction['example_id']
        reference = references[identifier]
        scores = score_one(prediction['raw_output'], reference['expected'])
        parsed = strict_json(prediction['raw_output'])
        differences = []
        if not scores['format_valid']:
            differences.append('output_contract_failure')
        else:
            expected = reference['expected']
            if parsed['status'] != expected['status']:
                differences.append('status')
            if set(parsed['reason_codes']) != set(expected['reason_codes']):
                differences.append('reason_codes')
            if parsed['status'] == expected['status'] == 'record':
                import math
                for field, value in expected['record'].items():
                    observed = parsed['record'][field]
                    same = (math.isclose(observed, value, rel_tol=0, abs_tol=1e-6)
                            if type(value) in (int, float) else observed == value)
                    if not same:
                        differences.append('record.' + field)
        audit.append({'example_id': identifier, 'case_id': reference['case_id'], 'family': reference['family'],
                      'instruction': inputs[identifier]['instruction'], 'raw_model_output': prediction['raw_output'],
                      'provisional_reference': reference['expected'], 'reference_contract_correct': scores['semantic_correct'],
                      'reference_differences': differences, 'validator': check})
    OUT.mkdir(parents=True)
    (OUT / 'case_audit.json').write_text(json.dumps(audit, indent=2), encoding='utf-8')
    flat = [{'example_id': row['example_id'], 'case_id': row['case_id'], 'family': row['family'],
             'reference_contract_correct': row['reference_contract_correct'],
             'reference_differences': '|'.join(row['reference_differences']),
             'validator_decision': row['validator']['decision'], 'validator_check': row['validator']['check']}
            for row in audit]
    with (OUT / 'case_audit.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    summary = {'scope': 'Post-hoc replay of visible development cases; provisional references; no independent validation',
               'scheduled_cases': len(audit),
               'decisions': dict(Counter(row['validator']['decision'] for row in audit)),
               'checks': dict(Counter(row['validator']['check'] for row in audit)),
               'reference_correct': sum(row['reference_contract_correct'] for row in audit),
               'reference_incorrect_flagged': sum(not row['reference_contract_correct'] and row['validator']['decision'] == 'flag' for row in audit),
               'reference_correct_flagged': sum(row['reference_contract_correct'] and row['validator']['decision'] == 'flag' for row in audit),
               'reference_incorrect_agreed': sum(not row['reference_contract_correct'] and row['validator']['decision'] == 'agrees_with_baseline' for row in audit),
               'unresolved': sum(row['validator']['decision'] == 'unresolved' for row in audit),
               'reference_difference_counts_nonexclusive': dict(Counter(value for row in audit for value in row['reference_differences'])),
               'limitation': 'The validator reuses the parser already fitted to these references/cases. Perfect flagging here is not new robustness evidence and does not establish that an LLM is needed.'}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    paths = [DATA / 'inputs.jsonl', DATA / 'references.jsonl', SAVED / 'predictions.jsonl',
             Path(__file__), Path(__file__).with_name('metadata_validation.py'),
             Path(__file__).with_name('metadata_parser.py'), Path(__file__).with_name('pilot_scoring.py')]
    (OUT / 'provenance.json').write_text(json.dumps({
        'new_model_inference': False, 'repair_or_retry': False,
        'source_sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    }, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
