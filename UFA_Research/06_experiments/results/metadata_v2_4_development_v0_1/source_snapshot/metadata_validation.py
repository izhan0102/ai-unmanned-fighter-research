"""Development-only metadata agreement checks, not independent semantic validation.

No reference-file reads, output repair, persistence or aircraft actions.
An agreement means agreement with the bounded development parser only.
"""
import json
import math
from metadata_parser import interpret
from pilot_scoring import score_one, strict_json, valid_output


def inspect_response(instruction, raw_output):
    try:
        parsed = strict_json(raw_output)
        contract_valid = valid_output(parsed)
    except (ValueError, TypeError, KeyError, OverflowError):
        contract_valid = False
    if not contract_valid:
        return {'decision': 'flag', 'check': 'output_contract_failure', 'baseline_output': None,
                'differences': [], 'limit': 'No interpretation judgement for contract-invalid output'}
    try:
        baseline = interpret(instruction)
    except (ValueError, KeyError, ArithmeticError) as error:
        return {'decision': 'unresolved', 'check': 'baseline_coverage_failure', 'baseline_output': None,
                'differences': [], 'error': f'{type(error).__name__}: {error}',
                'limit': 'No supported baseline interpretation; do not infer correctness'}
    if not score_one(json.dumps(baseline), baseline)['format_valid']:
        return {'decision': 'unresolved', 'check': 'baseline_contract_failure',
                'baseline_output': baseline, 'differences': [], 'limit': 'Baseline violates output contract'}
    comparison = score_one(raw_output, baseline)
    differences = []
    if parsed['status'] != baseline['status']:
        differences.append('status')
    if set(parsed['reason_codes']) != set(baseline['reason_codes']):
        differences.append('reason_codes')
    if parsed['status'] == baseline['status'] == 'record':
        for field, value in baseline['record'].items():
            observed = parsed['record'][field]
            equal = (math.isclose(observed, value, rel_tol=0, abs_tol=1e-6)
                     if type(value) in (int, float) else observed == value)
            if not equal:
                differences.append('record.' + field)
    return {'decision': 'agrees_with_baseline' if comparison['semantic_correct'] else 'flag',
            'check': 'baseline_agreement' if comparison['semantic_correct'] else 'baseline_disagreement',
            'baseline_output': baseline, 'differences': differences,
            'limit': 'Parser agreement is not independent truth, permission or physical feasibility'}
