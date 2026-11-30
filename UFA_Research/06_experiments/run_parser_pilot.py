"""Run the conventional interpreter without giving it references or case IDs."""
import csv
import hashlib
import json
from pathlib import Path
import platform
import time

from metadata_parser import interpret
from pilot_scoring import summarise

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '04_data' / 'development_pilot_v0_1'
OUT = ROOT / '06_experiments' / 'results' / 'parser_development_v0_1'


def main():
    inputs = [json.loads(line) for line in (DATA / 'inputs.jsonl').read_text(encoding='utf-8').splitlines()]
    predictions = []
    for row in inputs:
        start, error = time.perf_counter(), None
        try:
            raw = json.dumps(interpret(row['instruction']), allow_nan=False)
        except Exception as exception:
            raw, error = '', f'{type(exception).__name__}: {exception}'
        predictions.append({'example_id': row['example_id'], 'raw_output': raw, 'error': error,
                            'elapsed_s': time.perf_counter() - start})
    # Reference answers are opened only after prediction generation.
    references = [json.loads(line) for line in (DATA / 'references.jsonl').read_text(encoding='utf-8').splitlines()]
    summary, details = summarise(predictions, references)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'predictions.jsonl').write_text(''.join(json.dumps(row) + '\n' for row in predictions), encoding='utf-8')
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    with (OUT / 'scores.csv').open('w', newline='', encoding='utf-8') as output:
        writer = csv.DictWriter(output, fieldnames=list(details[0]))
        writer.writeheader()
        writer.writerows(details)
    files = [DATA / 'inputs.jsonl', DATA / 'references.jsonl', DATA / 'task_contract.md',
             Path(__file__), Path(__file__).with_name('metadata_parser.py'),
             Path(__file__).with_name('pilot_scoring.py')]
    metadata = {'python': platform.python_version(), 'run_type': 'single development pass; rules developed on these fixtures',
                'inputs_to_parser': 'instruction text only',
                'file_sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in files}}
    (OUT / 'run_metadata.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2))
    for row in details:
        if not row['semantic_correct']:
            print('Development failure:', row['example_id'], row['error'])


if __name__ == '__main__':
    main()
