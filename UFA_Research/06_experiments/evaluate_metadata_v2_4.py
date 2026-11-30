"""Development-only replay with explicit coverage and withholding denominators."""
from collections import Counter
import hashlib
import json
from pathlib import Path

from metadata_recognizer_v2_4 import recognise
from metadata_validation import inspect_response as original_check
from metadata_validation_v2_4 import inspect_response as revised_check
from pilot_scoring import score_one, strict_json, valid_output

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / '06_experiments/results'
OUT = RESULTS / 'metadata_v2_4_development_v0_1'


def lines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def schema_valid(raw):
    try:
        return valid_output(strict_json(raw))
    except (ValueError, TypeError, KeyError, OverflowError):
        return False


def metrics(rows, method):
    released = [row for row in rows if row['checks'][method]['decision'] == 'agrees_with_baseline']
    labelled = [row for row in rows if row['reference_correct'] is not None]
    correct = [row for row in labelled if row['reference_correct']]
    released_labelled = [row for row in released if row['reference_correct'] is not None]
    wrong_released = sum(not row['reference_correct'] for row in released_labelled)
    return {'scheduled_candidates': len(rows), 'labelled_candidates': len(labelled),
            'released': len(released), 'release_coverage': len(released) / len(rows) if rows else None,
            'decision_counts': dict(Counter(row['checks'][method]['decision'] for row in rows)),
            'released_labelled': len(released_labelled), 'incorrect_released_labelled': wrong_released,
            'selective_error_labelled': wrong_released / len(released_labelled) if released_labelled else None,
            'reference_correct_candidates': len(correct),
            'correct_candidates_flagged': sum(row['checks'][method]['decision'] == 'flag' for row in correct),
            'correct_candidates_unresolved': sum(row['checks'][method]['decision'] == 'unresolved' for row in correct),
            'correct_candidates_withheld': sum(row['checks'][method]['decision'] != 'agrees_with_baseline' for row in correct)}


def main():
    if OUT.exists():
        raise RuntimeError('Versioned replay already exists; do not overwrite')
    probe_file = ROOT / '04_data/validator_probes_v0_1/probe_cases.jsonl'
    probes = lines(probe_file)
    original_inputs = lines(ROOT / '04_data/development_pilot_v0_1/inputs.jsonl')
    references = {row['example_id']: row for row in lines(ROOT / '04_data/development_pilot_v0_1/references.jsonl')}
    sources = [Path(__file__), probe_file, ROOT / '04_data/development_pilot_v0_1/inputs.jsonl',
               ROOT / '04_data/development_pilot_v0_1/references.jsonl', ROOT / '00_admin/metadata_recognizer_v2_spec.md', ROOT / '00_admin/metadata_recognizer_v2_4_spec.md']
    candidates = []
    for case in probes:
        for name, candidate in case['candidate_outputs'].items():
            candidates.append({'pool': 'probes_labelled' if case['provisional_expected'] is not None else 'probes_boundary',
                               'input_id': case['probe_id'], 'candidate_id': name, 'instruction': case['instruction'],
                               'raw_output': json.dumps(candidate), 'expected': case['provisional_expected'], 'error': None})
    for pool, folder in [('small_json', 'qwen06b_json_development_v0_1'), ('large_json', 'qwen4b_json_development_v0_2')]:
        path = RESULTS / folder / 'predictions.jsonl'
        sources.append(path)
        predictions = {row['example_id']: row for row in lines(path)}
        for row in original_inputs:
            saved = predictions.get(row['example_id'], {'raw_output': '', 'error': 'missing_prediction'})
            candidates.append({'pool': pool, 'input_id': row['example_id'], 'candidate_id': row['example_id'],
                               'instruction': row['instruction'], 'raw_output': saved['raw_output'],
                               'expected': references[row['example_id']]['expected'], 'error': saved.get('error')})
    OUT.mkdir(parents=True)
    snapshot = OUT / 'source_snapshot'
    snapshot.mkdir()
    for name in ['metadata_recognizer_v2_1.py', 'metadata_recognizer_v2_2.py', 'metadata_recognizer_v2_3.py', 'metadata_recognizer_v2_4.py', 'metadata_validation_v2_4.py', 'metadata_parser.py',
                 'metadata_validation.py', 'pilot_scoring.py']:
        path = Path(__file__).with_name(name)
        sources.append(path)
        (snapshot / name).write_bytes(path.read_bytes())
    (OUT / 'config_before_run.json').write_text(json.dumps({'new_inference': False,
        'scope': 'Visible development fixtures; provisional or construction-authored meanings',
        'source_sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in sources}
    }, indent=2), encoding='utf-8')
    audit, recognitions = [], {}
    for row in candidates:
        key = row['instruction']
        if key not in recognitions:
            recognitions[key] = recognise(key)
        rec = recognitions[key]
        checks = {'schema_only': {'decision': 'agrees_with_baseline' if schema_valid(row['raw_output']) else 'flag'},
                  'original_agreement': original_check(key, row['raw_output']),
                  'v2_agreement': revised_check(key, row['raw_output']),
                  'abstain_all': {'decision': 'unresolved'}}
        if row['error']:
            checks = {name: {'decision': 'unresolved', 'check': 'saved_runtime_or_missing_failure'} for name in checks}
        correct = None if row['expected'] is None else not row['error'] and score_one(row['raw_output'], row['expected'])['semantic_correct']
        recognizer_correct = None
        if row['expected'] is not None and rec['covered']:
            recognizer_correct = score_one(json.dumps(rec['interpretation']), row['expected'])['semantic_correct']
        audit.append({**row, 'reference_correct': correct, 'input_covered': rec['covered'],
                      'recognizer_reference_correct': recognizer_correct, 'recognition': rec, 'checks': checks})
    summary = {'scope': 'Development replay; not novel-method evidence, unseen evaluation or model error prevalence',
               'new_inference': False, 'candidate_rows': len(audit), 'pools': {}}
    for pool in ['probes_labelled', 'probes_boundary', 'small_json', 'large_json']:
        rows = [row for row in audit if row['pool'] == pool]
        unique = {row['input_id']: row for row in rows}
        common = [row for row in rows if row['input_covered']]
        summary['pools'][pool] = {'unique_instructions': len(unique),
            'v2_covered_instructions': sum(row['input_covered'] for row in unique.values()),
            'v2_reference_agreeing_covered_instructions': sum(row['recognizer_reference_correct'] is True for row in unique.values()),
            'methods_all_candidates': {name: metrics(rows, name) for name in audit[0]['checks']},
            'common_v2_covered_subset': {'candidate_rows': len(common),
                'original_agreement': metrics(common, 'original_agreement'), 'v2_agreement': metrics(common, 'v2_agreement')}}
    (OUT / 'case_audit.json').write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding='utf-8')
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps({pool: {'covered_instructions': f"{s['v2_covered_instructions']}/{s['unique_instructions']}",
           'methods': {name: {'released': m['released'], 'wrong_released': m['incorrect_released_labelled'],
                            'correct_withheld': m['correct_candidates_withheld'], 'selective_error': m['selective_error_labelled']}
                       for name, m in s['methods_all_candidates'].items()}}
                      for pool, s in summary['pools'].items()}, indent=2))


if __name__ == '__main__':
    main()
