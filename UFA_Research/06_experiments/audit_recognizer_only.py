"""Replay the missing recognizer-only baseline; no new inference or source edits."""
from pathlib import Path
from collections import Counter
import json
import hashlib

from metadata_recognizer_v2_4 import recognise
from metadata_validation_v2_4 import inspect_response
from pilot_scoring import score_one

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / '06_experiments/results/metadata_v2_4_development_v0_1/case_audit.json'
OUT = ROOT / '06_experiments/results/recognizer_only_audit_v0_1'


def main():
    rows = json.loads(SOURCE.read_text(encoding='utf-8'))
    result = {}
    traces = []
    for pool in ['small_json', 'large_json']:
        cases = [r for r in rows if r['pool'] == pool]
        assert len(cases) == len({r['input_id'] for r in cases}) == 36
        counts = Counter(total=36)
        for row in cases:
            recognition = recognise(row['instruction'])
            decision = inspect_response(row['instruction'], row['raw_output'])
            assert decision['decision'] == row['checks']['v2_agreement']['decision']
            covered = recognition['covered']
            released = decision['decision'] == 'agrees_with_baseline'
            assert not released or covered
            correct = (score_one(json.dumps(recognition['interpretation']), row['expected'])['semantic_correct']
                       if covered else None)
            counts['recognizer_covered'] += int(covered)
            counts['recognizer_reference_correct'] += int(correct is True)
            counts['checked_model_released'] += int(released)
            counts['checked_model_released_reference_correct'] += int(released and row['reference_correct'])
            counts['model_correct_outside_recognizer'] += int(not covered and row['reference_correct'])
            traces.append({'pool': pool, 'input_id': row['input_id'], 'covered': covered,
                           'recognizer_reference_correct': correct, 'model_reference_correct': row['reference_correct'],
                           'checked_model_released': released})
        result[pool] = dict(counts)
    OUT.mkdir(exist_ok=True)
    report = {'date': '2026-12-01', 'scope': 'Visible development replay with common-author provisional references',
              'new_model_inference': False, 'source_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              'source_code_hashes': {name: hashlib.sha256((Path(__file__).parent / name).read_bytes()).hexdigest()
                  for name in ['metadata_recognizer_v2_4.py', 'metadata_validation_v2_4.py', 'pilot_scoring.py']},
              'results': result, 'traces': traces,
              'interpretation': 'Checked-model acceptance cannot exceed recognizer coverage; no LLM benefit established here'}
    (OUT / 'audit.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
