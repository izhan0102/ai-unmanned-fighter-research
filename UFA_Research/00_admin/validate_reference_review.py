"""Validate review completeness, not reviewer independence or reference truth."""
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '06_experiments'))
from pilot_scoring import strict_json, valid_output


def validate(form, declaration, expected_instructions):
    errors = []
    identifiers = [row['review_id'] for row in form]
    if len(set(identifiers)) != len(identifiers) or set(identifiers) != set(expected_instructions):
        errors.append('Missing, duplicate or unknown review IDs')
    for row in form:
        identifier = row['review_id']
        if row['instruction'] != expected_instructions.get(identifier):
            errors.append(f'{identifier}: instruction changed or unknown')
        if row['judgement'] not in ('answerable', 'ambiguous', 'contract_defect'):
            errors.append(f'{identifier}: judgement missing or invalid')
        if not row['rationale'].strip():
            errors.append(f'{identifier}: rationale missing')
        if row['judgement'] == 'answerable':
            try:
                if not valid_output(strict_json(row['expected_json'])):
                    raise ValueError('invalid task response')
            except (ValueError, TypeError, KeyError, OverflowError):
                errors.append(f'{identifier}: expected_json is not contract-valid')
        elif row['judgement'] in ('ambiguous', 'contract_defect'):
            if not row['issue'].strip() or row['expected_json'].strip():
                errors.append(f'{identifier}: document issue and leave forced answer blank')
    for field in ('reviewer_code', 'review_date', 'independence_description'):
        if not declaration.get(field, '').strip():
            errors.append(f'Declaration missing {field}')
    if declaration.get('review_status') != 'complete':
        errors.append('Reviewer has not declared completion')
    if declaration.get('prior_exposure_to_references_or_outputs') not in ('yes', 'no'):
        errors.append('Prior exposure not reported')
    if declaration.get('review_done_without_model_generated_answers') not in ('yes', 'no'):
        errors.append('Answer-generation assistance not reported')
    return errors


def main():
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / '04_data/reference_review_v0_1'
    with (folder / 'review_form.csv').open(encoding='utf-8', newline='') as source:
        form = list(csv.DictReader(source))
    declaration = json.loads((folder / 'reviewer_declaration.json').read_text(encoding='utf-8'))
    mapping = json.loads((ROOT / '07_logs/reference_review_mapping_v0_1.json').read_text(encoding='utf-8'))
    inputs = [json.loads(line) for line in (ROOT / '04_data/development_pilot_v0_1/inputs.jsonl').read_text(encoding='utf-8').splitlines()]
    by_id = {row['example_id']: row['instruction'] for row in inputs}
    errors = validate(form, declaration, {key: by_id[value] for key, value in mapping.items()})
    print(json.dumps({'complete': not errors, 'errors': errors,
                      'limit': 'Completeness checks do not verify independence, expertise or correctness.'}, indent=2))
    return 1 if errors else 0


if __name__ == '__main__':
    raise SystemExit(main())
