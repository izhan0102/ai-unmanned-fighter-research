"""Versioned candidate checker; covered grammar agreement only, no output repair."""
from metadata_recognizer_v2_3 import recognise
from pilot_scoring import score_one, strict_json, valid_output


def inspect_response(instruction, raw_output):
    try:
        valid = valid_output(strict_json(raw_output))
    except (ValueError, TypeError, KeyError, OverflowError):
        valid = False
    if not valid:
        return {'decision': 'flag', 'check': 'output_contract_failure', 'recognition': None}
    recognition = recognise(instruction)
    if not recognition['covered']:
        return {'decision': 'unresolved', 'check': 'outside_declared_coverage', 'recognition': recognition}
    correct = score_one(raw_output, recognition['interpretation'])['semantic_correct']
    return {'decision': 'agrees_with_baseline' if correct else 'flag',
            'check': 'covered_agreement' if correct else 'covered_disagreement',
            'recognition': recognition,
            'limit': 'Agreement with the declared grammar, not independent truth or permission'}
