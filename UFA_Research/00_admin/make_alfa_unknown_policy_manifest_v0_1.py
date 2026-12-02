"""Save an explicit future-study eligibility view without changing author output."""
from pathlib import Path
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]

def main():
    source = ROOT / '06_experiments/results/alfa_population_annotation_v0_1/population_manifest.csv'
    out = ROOT / '04_data/alfa_unknown_quarantine_policy_v0_1'
    assert not out.exists(); out.mkdir()
    with source.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == 47
    retained = [r for r in rows if r['explicit_unknown'] == 'False']
    quarantined = [r for r in rows if r['explicit_unknown'] == 'True']
    assert len(retained) == 46 and len(quarantined) == 1
    for name, selected in [('provisional_eligible_manifest.csv', retained), ('quarantined_manifest.csv', quarantined)]:
        with (out / name).open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(selected)
    policy = {'date': '2026-12-02', 'policy': 'Exclude the explicitly no_ground_truth sequence from labelled evaluation; preserve all original artifact labels separately.',
              'source_path': str(source.relative_to(ROOT)), 'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
              'provisionally_eligible_sequences': 46, 'quarantined_sequences': 1, 'quarantined_rows': 2054,
              'eligibility_is_not_independent_label_or_health_validation': True,
              'raw_source_content_correspondence_is_not_verified_for_all_retained_sequences': True,
              'predictive_study_readiness': 'Pending label-policy review, source-group definition and frozen model/evaluation question.',
              'new_train_validation_test_split_created_by_this_policy_writer': False, 'novel_method_claim': False}
    (out / 'policy.json').write_text(json.dumps(policy, indent=2)+'\n', encoding='utf-8')
    print('Saved separate 46-sequence provisional and 1-sequence quarantine views; original labels unchanged.')

if __name__ == '__main__':
    main()
