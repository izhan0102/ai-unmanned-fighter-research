"""Mechanical integrity checks, not an independent semantic annotation audit."""
from collections import Counter, defaultdict
from decimal import Decimal
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '04_data' / 'development_pilot_v0_1'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_rows(name):
    return [json.loads(line) for line in (DATA / name).read_text(encoding='utf-8').splitlines()]


def validate(inputs, references, contrasts):
    input_ids = [row['example_id'] for row in inputs]
    ref_ids = [row['example_id'] for row in references]
    require(len(inputs) == 36 and len(references) == 36, 'Expected 36 development rows')
    require(len(set(input_ids)) == len(input_ids), 'Duplicate input IDs')
    require(len(set(ref_ids)) == len(ref_ids), 'Duplicate reference IDs')
    require(set(input_ids) == set(ref_ids), 'Input/reference IDs differ')
    require(len({row['instruction'] for row in inputs}) == len(inputs), 'Duplicate instructions')
    for row in inputs:
        require(set(row) == {'example_id', 'instruction'}, 'Reference metadata leaked into inputs')
        require(isinstance(row['instruction'], str) and row['instruction'].strip(), 'Empty instruction')
    groups = defaultdict(list)
    statuses = Counter()
    for row in references:
        require(row['split'] == 'development_only', 'Unexpected split')
        require(row['reference_status'] == 'provisional_no_independent_annotation', 'Unjustified label claim')
        groups[row['case_id']].append(row)
        expected = row['expected']
        require(set(expected) == {'status', 'record', 'reason_codes'}, 'Output keys differ')
        statuses[expected['status']] += 1
        if expected['status'] == 'record':
            record = expected['record']
            require(set(record) == {'site_id', 'duration_s', 'height_m', 'height_reference'}, 'Record keys differ')
            require(record['site_id'] in {'ALPHA', 'BRAVO', 'CHARLIE'}, 'Unknown site')
            require(record['height_reference'] in {'AGL', 'MSL'}, 'Unknown vertical reference')
            require(expected['reason_codes'] == [], 'Unexpected record reason')
            for key in ('duration_s', 'height_m'):
                require(type(record[key]) in (int, float) and record[key] > 0, 'Invalid numeric field')
        else:
            require(expected['status'] in {'clarify', 'no_record', 'out_of_scope'}, 'Unknown status')
            require(expected['record'] is None, 'Partial/invented record')
            require(len(expected['reason_codes']) == 1, 'Expected one pilot reason')
    require(len(groups) == 12, 'Expected 12 source cases')
    gold = {}
    for case_id, rows in groups.items():
        require(len(rows) == 3, 'Expected three variants per source case')
        require(len({json.dumps(row['expected'], sort_keys=True) for row in rows}) == 1,
                'Reference meaning differs within a cluster')
        gold[case_id] = rows[0]['expected']
    # Separately specified arithmetic probes; these do not parse the prose.
    require(Decimal(str(gold['D001']['record']['height_m'])) == Decimal('100') * Decimal('0.3048'), '100 ft conversion')
    require(Decimal(str(gold['D010']['record']['height_m'])) == Decimal('50') * Decimal('0.3048'), '50 ft conversion')
    require(Decimal(str(gold['D002']['record']['duration_s'])) == Decimal('1.5') * Decimal('60'), '1.5 minute conversion')
    for pair in contrasts:
        before = gold[pair['source_case']]['record']
        after = gold[pair['changed_case']]['record']
        changed = {key for key in before if before[key] != after[key]}
        require(changed == {pair['changed_field']}, 'Contrast does not change exactly its declared field')
    return {'examples': len(inputs), 'source_cases': len(groups), 'examples_by_status': dict(statuses),
            'contrastive_pairs': len(contrasts), 'mechanical_checks': 'passed',
            'independent_semantic_annotation': 'not_done', 'model_evaluation': 'not_run'}


if __name__ == '__main__':
    report = validate(read_rows('inputs.jsonl'), read_rows('references.jsonl'),
                      json.loads((DATA / 'contrastive_pairs.json').read_text(encoding='utf-8')))
    (ROOT / '07_logs' / 'part_05_pilot_validation.json').write_text(
        json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report, indent=2))
