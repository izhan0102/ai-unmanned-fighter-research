"""Execute a finite construction/mutation stress set against unchanged subjects."""
from collections import Counter
from fractions import Fraction
import hashlib
import json
from pathlib import Path

from metadata_recognizer_v2_4 import recognise
from metadata_validation_v2_4 import inspect_response as frozen_check
from metadata_validation import inspect_response as old_check
from pilot_scoring import score_one, strict_json, valid_output

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '04_data/frozen_stress_v0_1'
OUT = ROOT / '06_experiments/results/frozen_stress_v0_1'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def lines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def schema_valid(raw):
    try:
        return valid_output(strict_json(raw))
    except (ValueError, TypeError, KeyError, OverflowError):
        return False


def metrics(rows, method):
    labelled = [row for row in rows if row['reference_correct'] is not None]
    accepted = [row for row in labelled if row['decisions'][method] == 'agrees_with_baseline']
    correct = [row for row in labelled if row['reference_correct']]
    errors = sum(not row['reference_correct'] for row in accepted)
    return {'scheduled_candidates': len(rows), 'labelled_candidates': len(labelled),
            'decisions': dict(Counter(row['decisions'][method] for row in rows)),
            'released_labelled': len(accepted), 'incorrect_released_labelled': errors,
            'selective_error_labelled': errors / len(accepted) if accepted else None,
            'correct_labelled_candidates': len(correct),
            'correct_flagged': sum(row['decisions'][method] == 'flag' for row in correct),
            'correct_unresolved': sum(row['decisions'][method] == 'unresolved' for row in correct),
            'correct_withheld': sum(row['decisions'][method] != 'agrees_with_baseline' for row in correct),
            'runtime_error_candidates': sum(bool(row['runtime_errors']) for row in rows)}


def main():
    if OUT.exists():
        raise RuntimeError('Stress evidence exists; preserve the first attempt')
    freeze = load(ROOT / '00_admin/frozen_candidate_v2_4.json')
    frozen_checks = {path: digest(ROOT / path) == expected for path, expected in freeze['source_sha256'].items()}
    assert all(frozen_checks.values()), 'Frozen subject changed; do not execute this protocol'
    provenance = load(DATA / 'provenance.json')
    assert all(digest(ROOT / path) == value for path, value in provenance['source_sha256'].items())
    inputs = lines(DATA / 'inputs.jsonl')
    refs = {row['case_id']: row for row in lines(DATA / 'references.jsonl')}
    candidates = lines(DATA / 'candidates.jsonl')
    assert len({row['case_id'] for row in inputs}) == len(inputs) == provenance['unique_cases']
    assert set(refs) == {row['case_id'] for row in inputs}
    # A separate rational calculation checks the Decimal-labelled numeric parameters.
    for ref in refs.values():
        p = ref['parameters']
        duration = Fraction(p['duration_value']) * (60 if p['duration_unit'] == 'minutes' else 1)
        height = Fraction(p['height_value']) * (Fraction(381, 1250) if p['height_unit'] == 'feet' else 1)
        assert duration == Fraction(p['canonical_duration_decimal'])
        assert height == Fraction(p['canonical_height_decimal'])
        if ref['expected'] is not None and ref['expected']['status'] == 'record':
            assert abs(float(duration) - ref['expected']['record']['duration_s']) <= 1e-6
            assert abs(float(height) - ref['expected']['record']['height_m']) <= 1e-6
    OUT.mkdir(parents=True)
    snapshot = OUT / 'source_snapshot'
    snapshot.mkdir()
    source_paths = [ROOT / path for path in freeze['source_sha256']]
    source_paths += [ROOT / '06_experiments/metadata_validation.py', ROOT / '06_experiments/metadata_parser.py',
                     ROOT / '00_admin/frozen_stress_protocol_v0_1.md', ROOT / '00_admin/build_frozen_stress.py',
                     ROOT / '00_admin/frozen_candidate_v2_4.json', Path(__file__)]
    for path in source_paths:
        if path.suffix == '.py':
            (snapshot / path.name).write_bytes(path.read_bytes())
    config = {'new_model_inference': False, 'frozen_source_checks': frozen_checks,
              'source_sha256': {str(path.relative_to(ROOT)): digest(path) for path in source_paths},
              'input_sha256': {name: digest(DATA / name) for name in ['inputs.jsonl', 'references.jsonl', 'candidates.jsonl']},
              'numeric_cross_check': 'All stored Decimal canonical values agree with separate Fraction arithmetic; template meaning is not independently annotated'}
    (OUT / 'config_before_run.json').write_text(json.dumps(config, indent=2), encoding='utf-8')
    interpretations, case_rows = {}, []
    for row in inputs:
        try:
            result, error = recognise(row['instruction']), None
        except Exception as exc:
            result, error = {'covered': False, 'interpretation': None}, f'{type(exc).__name__}: {exc}'
        interpretations[row['case_id']] = result
        ref = refs[row['case_id']]
        agrees = None
        if ref['expected'] is not None and result['covered']:
            agrees = score_one(json.dumps(result['interpretation']), ref['expected'])['semantic_correct']
        case_rows.append({**row, 'family': ref['family'], 'policy': ref['policy'],
                          'contexts': ref['contexts'], 'recognition': result, 'reference_agreement': agrees,
                          'runtime_error': error})
    by_id = {row['case_id']: row for row in inputs}
    audit = []
    for candidate in candidates:
        identifier = candidate['case_id']
        raw, instruction = json.dumps(candidate['output']), by_id[identifier]['instruction']
        expected = refs[identifier]['expected']
        if not schema_valid(raw):
            raise ValueError('Candidate generator produced a contract-invalid response')
        decisions = {'schema_only': 'agrees_with_baseline', 'abstain_all': 'unresolved'}
        errors = {}
        for name, check in [('original_agreement', old_check), ('frozen_v2_4', frozen_check)]:
            try:
                decisions[name] = check(instruction, raw)['decision']
            except Exception as exc:
                decisions[name] = 'unresolved'
                errors[name] = f'{type(exc).__name__}: {exc}'
        audit.append({**candidate, 'family': refs[identifier]['family'],
                      'reference_correct': None if expected is None else score_one(raw, expected)['semantic_correct'],
                      'decisions': decisions, 'runtime_errors': errors})
    methods = ['schema_only', 'original_agreement', 'frozen_v2_4', 'abstain_all']
    labelled = [row for row in case_rows if row['policy'] == 'construction_defined_reference']
    boundaries = [row for row in case_rows if row['policy'] == 'unresolved']
    summary = {'scope': 'Finite synthetic construction/mutation stress test; common authorship; not independent natural-language validation',
               'input_cases': len(inputs), 'candidate_rows': len(audit), 'labelled_input_cases': len(labelled),
               'boundary_input_cases': len(boundaries),
               'labelled_covered': sum(row['recognition']['covered'] for row in labelled),
               'labelled_covered_reference_agreement': sum(row['reference_agreement'] is True for row in labelled),
               'labelled_wrong_interpretations': sum(row['reference_agreement'] is False for row in labelled),
               'boundary_covered_against_declared_policy': sum(row['recognition']['covered'] for row in boundaries),
               'case_runtime_errors': sum(bool(row['runtime_error']) for row in case_rows),
               'labelled_candidate_methods': {name: metrics([row for row in audit if row['reference_correct'] is not None], name) for name in methods},
               'boundary_candidate_methods': {name: metrics([row for row in audit if row['reference_correct'] is None], name) for name in methods},
               'per_family': {family: {'cases': sum(row['family'] == family for row in case_rows),
                   'covered': sum(row['recognition']['covered'] for row in case_rows if row['family'] == family),
                   'reference_agreement': sum(row['reference_agreement'] is True for row in case_rows if row['family'] == family),
                   'candidate_methods': {name: metrics([row for row in audit if row['family'] == family], name) for name in methods}}
                   for family in sorted({row['family'] for row in case_rows})}}
    for name, rows in [('case_recognitions.jsonl', case_rows), ('candidate_decisions.jsonl', audit)]:
        (OUT / name).write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n' for row in rows), encoding='utf-8')
    failures = [row for row in case_rows if row['runtime_error'] or
                row['policy'] == 'construction_defined_reference' and (not row['recognition']['covered'] or row['reference_agreement'] is not True) or
                row['policy'] == 'unresolved' and row['recognition']['covered']]
    (OUT / 'case_failures.json').write_text(json.dumps(failures, indent=2, ensure_ascii=False), encoding='utf-8')
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    print(json.dumps({key: value for key, value in summary.items() if key not in ['per_family', 'boundary_candidate_methods']}, indent=2))


if __name__ == '__main__':
    main()
