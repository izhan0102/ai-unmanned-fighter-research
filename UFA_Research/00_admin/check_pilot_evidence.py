"""Check saved pilot evidence without rerunning predictions or modifying results."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '06_experiments'))
from pilot_scoring import summarise
from analyse_local_pilot import outer_fence_only


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def main():
    refs = rows(ROOT / '04_data/development_pilot_v0_1/references.jsonl')
    checks = {}
    for name in ('parser_development_v0_1', 'qwen06b_development_v0_1'):
        folder = ROOT / '06_experiments/results' / name
        metadata = json.loads((folder / 'run_metadata.json').read_text())
        hashes = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
                  for path, digest in metadata['file_sha256'].items()}
        predictions = rows(folder / 'predictions.jsonl')
        computed, _ = summarise(predictions, refs)
        saved = json.loads((folder / 'summary.json').read_text())
        checks[name] = {'recorded_source_hashes_match': hashes,
                        'primary_summary_matches': all(saved[key] == value for key, value in computed.items()),
                        'prediction_rows': len(predictions)}
        assert all(hashes.values()) and checks[name]['primary_summary_matches']
        assert len(predictions) == 36
        if name.startswith('qwen'):
            transformed = [{**row, 'raw_output': outer_fence_only(row['raw_output'])[0]}
                           for row in predictions]
            diagnostic, _ = summarise(transformed, refs)
            saved_diagnostic = json.loads((folder / 'posthoc_fence_diagnostic.json').read_text())
            checks[name]['posthoc_summary_matches'] = all(saved_diagnostic[key] == value
                                                          for key, value in diagnostic.items())
            assert checks[name]['posthoc_summary_matches']
    destination = ROOT / '07_logs/part_06_evidence_checks.json'
    destination.write_text(json.dumps(checks, indent=2), encoding='utf-8')
    print(json.dumps(checks, indent=2))


if __name__ == '__main__':
    main()
