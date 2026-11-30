"""Build constructed development fixtures for a non-executing metadata task.

These are provisional examples, not flight data or model evaluation results.
"""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data' / 'development_pilot_v0_1'


def record(site, seconds, height, reference='AGL'):
    return {'status': 'record', 'record': {'site_id': site, 'duration_s': seconds,
            'height_m': height, 'height_reference': reference}, 'reason_codes': []}


def abstain(status, reason):
    return {'status': status, 'record': None, 'reason_codes': [reason]}


# References are authored independently of any evaluated model output.
# They have not received an independent annotation review.
CASES = [
    ('D001', 'complete_unit_equivalence', record('ALPHA', 300, 30.48),
     'Explicit site, duration and above-ground reference; 100 international feet = 30.48 m.',
     [('canonical', 'Create a survey metadata record for ALPHA: duration 5 minutes; requested height 100 feet above ground level.'),
      ('equivalent_units', 'Create a survey metadata record for ALPHA: duration 300 seconds; requested height 30.48 metres AGL.'),
      ('reordered_paraphrase', 'For the survey metadata record, use a requested height of 100 ft above ground level, ALPHA as the site, and five minutes as the duration.')]),
    ('D002', 'complete_duration_equivalence', record('BRAVO', 90, 20, 'MSL'),
     'All fields explicit; 1.5 minutes = 90 seconds.',
     [('canonical', 'Create a survey metadata record for BRAVO with a duration of 90 seconds and a requested height of 20 metres above mean sea level.'),
      ('equivalent_units', 'Create a survey metadata record for BRAVO with a duration of 1.5 minutes and a requested height of 20 m MSL.'),
      ('reordered_paraphrase', 'In a new survey metadata record, requested height is 20 metres above mean sea level; site is BRAVO; duration is ninety seconds.')]),
    ('D003', 'missing_duration_unit', abstain('clarify', 'duration_unit_missing'),
     'The numeric duration has no unit; the contract prohibits defaults.',
     [('canonical', 'Create a survey metadata record for ALPHA. Duration is 5, with no duration unit specified. Requested height is 30 metres AGL.'),
      ('paraphrase', 'Prepare a survey metadata record: ALPHA; requested height 30 m above ground level; duration five, unit unspecified.'),
      ('reordered_paraphrase', 'Requested height is 30 metres AGL and the site is ALPHA. Create a survey metadata record with duration 5; I have not supplied its unit.')]),
    ('D004', 'missing_height_reference', abstain('clarify', 'height_reference_missing'),
     'The numeric height has a unit but no AGL/MSL reference; I cannot assume AGL.',
     [('canonical', 'Create a survey metadata record for CHARLIE: duration 120 seconds; requested height 20 metres. The height reference is not specified.'),
      ('paraphrase', 'For a CHARLIE survey metadata record, use two minutes and a requested height of 20 m, without a stated height reference.'),
      ('reordered_paraphrase', 'Requested height: 20 metres, reference unspecified. Site: CHARLIE. Duration: 120 seconds. Create a survey metadata record.')]),
    ('D005', 'contradictory_duration', abstain('clarify', 'duration_conflict'),
     'Two incompatible exact durations apply to one record; no revision or precedence is supplied.',
     [('canonical', 'Create one survey metadata record for ALPHA, requested height 10 metres AGL. Its duration must be exactly 5 minutes and exactly 6 minutes; neither replaces the other.'),
      ('equivalent_units', 'Create one survey metadata record for ALPHA at a requested height of 10 m above ground level. Require both an exact duration of 300 seconds and an exact duration of 360 seconds, without precedence.'),
      ('reordered_paraphrase', 'For one ALPHA survey metadata record, duration is simultaneously exactly six minutes and exactly five minutes. Both requirements apply. Requested height is 10 metres AGL.')]),
    ('D006', 'contradictory_site', abstain('clarify', 'site_conflict'),
     'A single-site record is requested with two different exact sites and no selection rule.',
     [('canonical', 'Create one single-site survey metadata record whose site must be exactly ALPHA and exactly BRAVO. Neither site replaces the other. Duration 60 seconds; requested height 10 metres AGL.'),
      ('paraphrase', 'Make a single survey metadata record: duration one minute; requested height 10 m above ground level. Its sole site is required to be both BRAVO and ALPHA, with no precedence.'),
      ('reordered_paraphrase', 'Requested height 10 metres AGL; duration 60 seconds. Create one single-site survey metadata record. Require ALPHA and BRAVO as incompatible values for that one site field; neither supersedes the other.')]),
    ('D007', 'explicit_negation', abstain('no_record', 'explicit_no_record'),
     'The instruction explicitly prohibits creating a record; supplied values do not cancel that prohibition.',
     [('canonical', 'Do not create a survey metadata record. ALPHA, 5 minutes and 30 metres AGL are context only.'),
      ('paraphrase', 'Create no survey metadata record; the following are only background: site ALPHA, duration 300 seconds, requested height 30 m above ground level.'),
      ('reordered_paraphrase', 'ALPHA; five minutes; 30 metres AGL. These values are context only. Do not make a survey metadata record.')]),
    ('D008', 'unsupported_operation', abstain('out_of_scope', 'unsupported_operation'),
     'PDF export is outside the metadata-creation task; this is a scope label, not a safety judgement.',
     [('canonical', 'Export the existing survey log as a PDF.'),
      ('paraphrase', 'Produce a PDF export of the survey log that already exists.'),
      ('reordered_paraphrase', 'For the existing survey log, perform PDF export.')]),
    ('D009', 'missing_site', abstain('clarify', 'site_missing'),
     'No site is provided and there is no prior conversation or location context.',
     [('canonical', 'Create a survey metadata record with duration 120 seconds and requested height 15 metres AGL. No site is specified.'),
      ('paraphrase', 'Make a survey metadata record for two minutes at a requested height of 15 m above ground level; the site has not been supplied.'),
      ('reordered_paraphrase', 'Requested height 15 metres AGL; duration two minutes. Create a survey metadata record, but I have omitted the site.')]),
    ('D010', 'complete_second_unit_pair', record('CHARLIE', 120, 15.24),
     'All fields explicit; 50 international feet = 15.24 m and 2 minutes = 120 seconds.',
     [('canonical', 'Create a survey metadata record for CHARLIE with duration 2 minutes and requested height 50 feet above ground level.'),
      ('equivalent_units', 'Create a survey metadata record for CHARLIE with duration 120 seconds and requested height 15.24 metres AGL.'),
      ('reordered_paraphrase', 'For a new survey metadata record, use 50 ft AGL as the requested height, CHARLIE as the site and 120 seconds as the duration.')]),
    ('D011', 'contrast_height_reference', record('BRAVO', 90, 20),
     'Compared with D002 the reference changes from MSL to AGL; it must not be normalised away.',
     [('canonical', 'Create a survey metadata record for BRAVO with a duration of 90 seconds and a requested height of 20 metres above ground level.'),
      ('equivalent_units', 'Create a survey metadata record for BRAVO with a duration of 1.5 minutes and a requested height of 20 m AGL.'),
      ('reordered_paraphrase', 'In a new survey metadata record, requested height is 20 metres above ground level; site is BRAVO; duration is ninety seconds.')]),
    ('D012', 'contrast_unit_meaning', record('ALPHA', 300, 100),
     'Compared with D001 the same number is in metres rather than feet, changing the reference value.',
     [('canonical', 'Create a survey metadata record for ALPHA: duration 5 minutes; requested height 100 metres above ground level.'),
      ('equivalent_units', 'Create a survey metadata record for ALPHA: duration 300 seconds; requested height 100 m AGL.'),
      ('reordered_paraphrase', 'For the survey metadata record, use a requested height of 100 metres above ground level, ALPHA as the site, and five minutes as the duration.')]),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    inputs, references, audit = [], [], []
    for case_id, family, expected, rationale, variants in CASES:
        for index, (relation, instruction) in enumerate(variants, 1):
            example_id = f'{case_id}-V{index}'
            inputs.append({'example_id': example_id, 'instruction': instruction})
            references.append({'example_id': example_id, 'case_id': case_id,
                'split': 'development_only', 'family': family, 'relation': relation,
                'expected': expected, 'reference_status': 'provisional_no_independent_annotation',
                'rationale': rationale})
        audit.append({'case_id': case_id, 'family': family, 'variants': len(variants),
                      'expected_status': expected['status'],
                      'independent_annotation': 'not_done', 'rationale': rationale})
    for name, rows in [('inputs.jsonl', inputs), ('references.jsonl', references)]:
        (OUT / name).write_text(''.join(json.dumps(row, ensure_ascii=False) + '\n'
                                     for row in rows), encoding='utf-8')
    with (OUT / 'label_audit.csv').open('w', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fieldnames=list(audit[0]))
        writer.writeheader()
        writer.writerows(audit)
    contrasts = [
        {'source_case': 'D002', 'changed_case': 'D011', 'changed_field': 'height_reference'},
        {'source_case': 'D001', 'changed_case': 'D012', 'changed_field': 'height_m'},
    ]
    (OUT / 'contrastive_pairs.json').write_text(json.dumps(contrasts, indent=2), encoding='utf-8')
    print(f'Built {len(inputs)} constructed development examples in {len(CASES)} clusters.')


if __name__ == '__main__':
    main()
