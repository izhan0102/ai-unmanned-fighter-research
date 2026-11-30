"""Prepare a blank human-review packet; never import reference labels or predictions."""
import csv
import hashlib
import json
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '04_data/development_pilot_v0_1'
OUT = ROOT / '04_data/reference_review_v0_1'


def main():
    if OUT.exists():
        raise RuntimeError('Review packet already exists; use a new version instead of overwriting it')
    rows = [json.loads(line) for line in (DATA / 'inputs.jsonl').read_text(encoding='utf-8').splitlines()]
    random.Random(20261130).shuffle(rows)
    OUT.mkdir(parents=True)
    with (OUT / 'review_form.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=['review_id', 'instruction', 'judgement', 'expected_json', 'rationale', 'issue'])
        writer.writeheader()
        for index, row in enumerate(rows, 1):
            writer.writerow({'review_id': f'R{index:03}', 'instruction': row['instruction'],
                             'judgement': '', 'expected_json': '', 'rationale': '', 'issue': ''})
    # Keep outside the shareable packet; the public repository is not a blinded environment.
    mapping = {f'R{index:03}': row['example_id'] for index, row in enumerate(rows, 1)}
    (ROOT / '07_logs/reference_review_mapping_v0_1.json').write_text(json.dumps(mapping, indent=2), encoding='utf-8')
    contract = (DATA / 'task_contract.md').read_bytes()
    (OUT / 'task_contract.md').write_bytes(contract)
    attestation = {'reviewer_code': '', 'review_date': '', 'prior_exposure_to_references_or_outputs': 'not_reported',
                   'review_done_without_model_generated_answers': 'not_reported',
                   'independence_description': '', 'review_status': 'not_started'}
    (OUT / 'reviewer_declaration.json').write_text(json.dumps(attestation, indent=2), encoding='utf-8')
    provenance = {'status': 'Blank review packet; no independent review completed', 'shuffle_seed': 20261130,
                  'input_sha256': hashlib.sha256((DATA / 'inputs.jsonl').read_bytes()).hexdigest(),
                  'contract_sha256': hashlib.sha256(contract).hexdigest(), 'rows': len(rows),
                  'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}
    (OUT / 'packet_provenance.json').write_text(json.dumps(provenance, indent=2), encoding='utf-8')
    print(json.dumps(provenance, indent=2))


if __name__ == '__main__':
    main()
