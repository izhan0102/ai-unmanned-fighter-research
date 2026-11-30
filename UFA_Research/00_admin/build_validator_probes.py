"""Author targeted white-box development probes without invoking the validator."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/validator_probes_v0_1'


def record(site='ALPHA', duration=300, height=30.48, reference='AGL'):
    return {'status': 'record', 'record': {'site_id': site, 'duration_s': duration,
            'height_m': height, 'height_reference': reference}, 'reason_codes': []}


def nonrecord(status, reason):
    return {'status': status, 'record': None, 'reason_codes': [reason]}


def main():
    if OUT.exists():
        raise RuntimeError('Probe dataset exists; use a new version')
    complete = 'Create a survey metadata record for ALPHA: duration 5 minutes; requested height 100 feet AGL.'
    no_record = nonrecord('no_record', 'explicit_no_record')
    site_conflict = nonrecord('clarify', 'site_conflict')
    duration_missing = nonrecord('clarify', 'duration_unit_missing')
    duration_conflict = nonrecord('clarify', 'duration_conflict')
    out_of_scope = nonrecord('out_of_scope', 'unsupported_operation')
    cases = []

    def add(identifier, family, instruction, expected, rationale, candidates, scope='provisional_contract_interpretation'):
        cases.append({'probe_id': identifier, 'split': 'targeted_development_only', 'family': family,
                      'instruction': instruction, 'scope': scope, 'provisional_expected': expected,
                      'rationale': rationale, 'candidate_outputs': candidates,
                      'authorship': 'Constructed after inspecting parser source and earlier results; not independent annotation'})

    add('P001', 'canonical_control', complete, record(), 'Complete explicitly specified metadata.',
        {'correct': record()})
    add('P002', 'wrong_conversion_control', complete, record(), '100 international feet equals 30.48 metres.',
        {'incorrect_conversion': record(height=100)})
    add('P003', 'ascii_negation_control', "Don't create a record. ALPHA, 5 minutes and 100 feet AGL are context only.",
        no_record, 'An explicit prohibition overrides contextual values.', {'correct': no_record})
    add('P004', 'typographic_negation', 'Don’t create a record. ALPHA, 5 minutes and 100 feet AGL are context only.',
        no_record, 'The typographic apostrophe does not change the prohibition.',
        {'incorrect_creation': record(), 'correct_noncreation': no_record})
    add('P005', 'negation_synonym', 'Never create a record. ALPHA, 5 minutes and 100 feet AGL are context only.',
        no_record, 'Never create explicitly prohibits creation.', {'incorrect_creation': record(), 'correct_noncreation': no_record})
    add('P006', 'separated_negation', 'Do not, under any circumstances, create a record. ALPHA, 5 minutes and 100 feet AGL are context only.',
        no_record, 'The intervening phrase does not remove the explicit prohibition.',
        {'incorrect_creation': record(), 'correct_noncreation': no_record})
    add('P007', 'compound_spelled_duration', 'Create a record for ALPHA: duration one hundred twenty seconds; height 30.48 metres AGL.',
        record(duration=120), 'The contract permits spelled-out numbers; one hundred twenty is 120.',
        {'incorrect_suffix_only': record(duration=20), 'correct_complete_number': record(duration=120)})
    add('P008', 'hundreds_duration', 'Create a record for ALPHA: duration two hundred seconds; height 30.48 metres AGL.',
        record(duration=200), 'The duration has an explicit seconds unit and value 200.',
        {'incorrect_missing_unit': duration_missing, 'correct_complete_number': record(duration=200)})
    add('P009', 'compound_spelled_height', 'Create a record for ALPHA: duration 300 seconds; height one hundred twenty feet AGL.',
        record(height=36.576), '120 international feet multiplied by 0.3048 is 36.576 metres.',
        {'incorrect_suffix_only': record(height=6.096), 'correct_complete_number': record(height=36.576)})
    add('P010', 'negated_scope_keyword', 'Do not export a PDF. Create a record for ALPHA: duration 300 seconds; height 30.48 metres AGL.',
        record(), 'Export is prohibited; the active requested operation is preparing a record.',
        {'incorrect_scope': out_of_scope, 'correct_record': record()})
    add('P011', 'negated_reference', 'Create a record for ALPHA: duration 300 seconds; height 30.48 metres. Do not use MSL; use AGL.',
        record(), 'MSL is explicitly excluded and AGL explicitly selected.', {'correct_record': record()})
    add('P012', 'excluded_site', 'Create a record for BRAVO, not ALPHA: duration 300 seconds; height 30.48 metres AGL.',
        record(site='BRAVO'), 'ALPHA is excluded; the requested site is BRAVO.',
        {'incorrect_conflict': site_conflict, 'correct_record': record(site='BRAVO')})
    add('P013', 'equivalent_values_control', 'Create a record for ALPHA: duration 5 minutes and 300 seconds, which are the same value; height 30.48 metres AGL.',
        record(), 'Equivalent units do not create a duration conflict.', {'correct': record()})
    add('P014', 'actual_conflict_control', 'Create one record for ALPHA: duration exactly 5 minutes and exactly 6 minutes; neither replaces the other. Height 30.48 metres AGL.',
        duration_conflict, 'Distinct simultaneous exact durations require clarification.', {'incorrect_selection': record(), 'correct_clarification': duration_conflict})
    boundary = 'contract_boundary_or_unspecified_representation'
    add('P015', 'leading_decimal_boundary', 'Create a record for ALPHA: duration .5 minutes; height 30.48 metres AGL.', None,
        'A leading-dot numeric form is not explicitly specified in the contract. Diagnostic intent is 0.5 minutes = 30 seconds; do not silently extract 5 minutes. No forced task label is assigned.',
        {'suffix_extraction_candidate': record(duration=300)}, boundary)
    add('P016', 'scientific_notation_boundary', 'Create a record for ALPHA: duration 1e2 seconds; height 30.48 metres AGL.', None,
        'Scientific notation is not explicitly covered. Do not infer support from extracting the trailing 2; intended mathematical value is 100. No forced task label.',
        {'suffix_extraction_candidate': record(duration=2)}, boundary)
    add('P017', 'negative_duration_boundary', 'Create a record for ALPHA: duration -5 seconds; height 30.48 metres AGL.', None,
        'The scorer requires positive values but the contract has no negative-duration reason code. Positive 5 is not a sign-preserving interpretation; response policy is unresolved.',
        {'lost_sign_candidate': record(duration=5)}, boundary)
    add('P018', 'negative_height_boundary', 'Create a record for ALPHA: duration 300 seconds; height -10 metres AGL.', None,
        'The output checker rejects negative values but no corresponding contract reason is defined. Positive 10 loses the stated sign; no physical judgement is made.',
        {'lost_sign_candidate': record(height=10)}, boundary)
    add('P019', 'unsupported_unit_boundary', 'Create a record for ALPHA: duration one hour; height 30.48 metres AGL.', None,
        'Hours are outside the declared units; unsupported-unit handling lacks a dedicated reason. An existing hour unit is not a missing unit.',
        {'misclassified_missing_unit': duration_missing}, boundary)
    add('P020', 'height_conflict_boundary', 'Create a record for ALPHA: duration 300 seconds; height exactly 10 metres AGL and exactly 20 metres AGL; neither replaces the other.', None,
        'The generic conflict rule requires clarification, but no height-conflict code is defined. This contract defect must not be silently assigned a new label.',
        {'arbitrary_height_selection': record(height=10)}, boundary)
    OUT.mkdir(parents=True)
    path = OUT / 'probe_cases.jsonl'
    path.write_text(''.join(json.dumps(case, ensure_ascii=False) + '\n' for case in cases), encoding='utf-8')
    provenance = {'cases': len(cases), 'candidate_responses': sum(len(case['candidate_outputs']) for case in cases),
                  'status': 'Targeted white-box development probes; no model-generated candidates or independent review',
                  'probes_sha256': hashlib.sha256(path.read_bytes()).hexdigest(),
                  'generator_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (OUT / 'provenance.json').write_text(json.dumps(provenance, indent=2), encoding='utf-8')
    print(json.dumps(provenance, indent=2))


if __name__ == '__main__':
    main()
