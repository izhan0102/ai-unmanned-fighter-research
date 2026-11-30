"""Post-hoc format diagnostic, kept separate from the frozen strict primary score.

The diagnostic was added after observing fenced JSON in the first saved model
responses. It strips only a complete outer Markdown fence, never repairs fields,
and is not a replacement for the strict evaluation.
"""
import csv
import hashlib
import json
from pathlib import Path
import re

from pilot_scoring import score_one, summarise

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '04_data' / 'development_pilot_v0_1'
OUT = ROOT / '06_experiments' / 'results' / 'qwen06b_development_v0_1'
FENCE = re.compile(r'\A\s*```(?:json)?\s*\n(.*?)\n```\s*\Z', re.S | re.I)


def outer_fence_only(text):
    match = FENCE.fullmatch(text)
    return (match.group(1), True) if match else (text, False)


def main():
    rows = [json.loads(line) for line in (OUT / 'predictions.jsonl').read_text(encoding='utf-8').splitlines()]
    refs = [json.loads(line) for line in (DATA / 'references.jsonl').read_text(encoding='utf-8').splitlines()]
    reference_by_id = {row['example_id']: row for row in refs}
    diagnostic, audit = [], []
    for row in rows:
        raw, stripped = outer_fence_only(row['raw_output'])
        diagnostic.append({**row, 'raw_output': raw})
        primary = score_one(row['raw_output'], reference_by_id[row['example_id']]['expected'])
        secondary = score_one(raw, reference_by_id[row['example_id']]['expected'])
        audit.append({'example_id': row['example_id'], 'outer_fence_removed': stripped,
                      'strict_format_valid': primary['format_valid'],
                      'strict_contract_correct': primary['semantic_correct'],
                      'diagnostic_format_valid': secondary['format_valid'],
                      'diagnostic_contract_correct': secondary['semantic_correct']})
    summary, details = summarise(diagnostic, refs)
    summary.update({'analysis_status': 'POST-HOC diagnostic after first saved responses; not primary score',
                    'transformation': 'Remove one whole-response outer Markdown fence only; no field/prose repair',
                    'outer_fence_removed_count': sum(row['outer_fence_removed'] for row in audit),
                    'primary_results': 'summary.json unchanged',
                    'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()})
    (OUT / 'posthoc_fence_diagnostic.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    (OUT / 'posthoc_diagnostic_scores.json').write_text(json.dumps(details, indent=2), encoding='utf-8')
    with (OUT / 'format_diagnostic_audit.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(audit[0]))
        writer.writeheader()
        writer.writerows(audit)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
