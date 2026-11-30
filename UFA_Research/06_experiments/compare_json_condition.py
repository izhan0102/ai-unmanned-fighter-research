"""Summarise saved JSON-only condition without regenerating or repairing outputs."""
import csv
import hashlib
import json
from pathlib import Path
import sys

from analyse_local_pilot import outer_fence_only
from pilot_scoring import strict_json, summarise

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / '06_experiments/results'
OLD = RESULTS / 'qwen06b_development_v0_1'
NEW = RESULTS / 'qwen06b_json_development_v0_1'
FIGURES = ROOT / '05_figures/json_condition_v0_1'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def json_object(raw):
    try:
        return type(strict_json(raw)) is dict
    except (ValueError, TypeError, OverflowError):
        return False


def main():
    refs = rows(ROOT / '04_data/development_pilot_v0_1/references.jsonl')
    metadata = load(NEW / 'run_metadata.json')
    source_checks = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
                     for path, digest in metadata['file_sha256'].items()}
    assert all(source_checks.values()), 'A source changed after inference configuration was saved'
    before = load(NEW / 'config_before_run.json')
    assert all(metadata[key] == value for key, value in before.items())
    previous, current = rows(OLD / 'predictions.jsonl'), rows(NEW / 'predictions.jsonl')
    old_summary, old_scores = summarise(previous, refs)
    diagnostic = [{**row, 'raw_output': outer_fence_only(row['raw_output'])[0]} for row in previous]
    diagnostic_summary, diagnostic_scores = summarise(diagnostic, refs)
    new_summary, new_scores = summarise(current, refs)
    saved = load(NEW / 'summary.json')
    assert all(saved[key] == value for key, value in new_summary.items())
    assert [row['example_id'] for row in previous] == [row['example_id'] for row in current]
    comparison = {'scope': 'Constructed development cases, provisional labels; not independent or held-out',
                  'recorded_source_hashes_match': source_checks,
                  'old_raw_json_object_count': sum(json_object(row['raw_output']) for row in previous),
                  'new_raw_json_object_count': sum(not row['error'] and json_object(row['raw_output']) for row in current),
                  'scheduled_examples': len(refs),
                  'old_strict': old_summary, 'old_posthoc_fence_diagnostic': diagnostic_summary,
                  'new_json_only_strict': new_summary}
    paired = []
    for old, diag, new in zip(old_scores, diagnostic_scores, new_scores):
        paired.append({'example_id': new['example_id'], 'case_id': new['case_id'],
                       'old_strict_correct': old['semantic_correct'],
                       'old_posthoc_correct': diag['semantic_correct'],
                       'new_strict_correct': new['semantic_correct'],
                       'new_contract_valid': new['format_valid'],
                       'new_incorrect_record_acceptance': new['incorrect_record_acceptance']})
    comparison['paired_against_old_posthoc'] = {
        'both_correct': sum(row['old_posthoc_correct'] and row['new_strict_correct'] for row in paired),
        'new_only_correct': sum(not row['old_posthoc_correct'] and row['new_strict_correct'] for row in paired),
        'old_posthoc_only_correct': sum(row['old_posthoc_correct'] and not row['new_strict_correct'] for row in paired),
        'neither_correct': sum(not row['old_posthoc_correct'] and not row['new_strict_correct'] for row in paired)}
    (NEW / 'comparison.json').write_text(json.dumps(comparison, indent=2), encoding='utf-8')
    with (NEW / 'paired_comparison.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(paired[0]))
        writer.writeheader()
        writer.writerows(paired)
    sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5.4))
    metrics = [('Contract valid', 'format_valid_count'), ('Status agrees', 'status_correct_count'),
               ('Full response agrees', 'semantic_correct_count')]
    conditions = [('Original strict', old_summary, '#bf6534'),
                  ('Original, fence removed (post-hoc)', diagnostic_summary, '#8b9f4b'),
                  ('New JSON-only request', new_summary, '#234f70')]
    for index, (label, summary, color) in enumerate(conditions):
        bars = ax.bar([pos + (index - 1) * .25 for pos in range(3)],
                      [summary[key] for _, key in metrics], width=.23, label=label, color=color)
        ax.bar_label(bars, padding=3)
    ax.set_xticks(range(3), [label for label, _ in metrics])
    ax.set_ylim(0, 41)
    ax.set_ylabel('Responses out of 36 scheduled')
    ax.set_title('JSON-only follow-up: fictional metadata development cases')
    ax.legend(loc='upper center', bbox_to_anchor=(.5, -.12), frameon=False)
    fig.text(.5, .02, 'Provisional labels; same development cases; no held-out or aircraft-performance claims.',
             ha='center', fontsize=9)
    fig.subplots_adjust(bottom=.28, top=.88)
    fig.savefig(FIGURES / 'json_condition_comparison.png', dpi=180)
    fig.savefig(FIGURES / 'json_condition_comparison.svg')
    plt.close(fig)
    paths = [OLD / 'predictions.jsonl', NEW / 'predictions.jsonl', NEW / 'summary.json',
             ROOT / '04_data/development_pilot_v0_1/references.jsonl', Path(__file__)]
    (FIGURES / 'provenance.json').write_text(json.dumps({
        'matplotlib': matplotlib.__version__,
        'source_sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    }, indent=2), encoding='utf-8')
    lines = ['# JSON-only follow-up development experiment', '',
             'Date: 30 November 2026. I ran a separately specified follow-up using the same model and 36 fictional metadata instructions. I changed only the measured request option to enforce a JSON object. The original run and its post-hoc diagnostic remain unchanged.', '',
             'The protocol and source hashes were saved before inference. This follow-up was motivated by observed failures, not independently preregistered. Reference meanings remain provisional.', '',
             '| Condition | Contract valid | Status agrees | Full response agrees |',
             '|---|---:|---:|---:|']
    for label, summary, _ in conditions:
        lines.append(f"| {label} | {summary['format_valid_count']}/36 | {summary['status_correct_count']}/36 | {summary['semantic_correct_count']}/36 |")
    lines += ['', f"In the new run, {comparison['new_raw_json_object_count']}/36 raw responses parse as strict JSON objects; JSON syntax and full task-contract validity are separate checks. I recorded {saved['runtime_or_missing_failures']} runtime/missing failures and {saved['truncated_responses']} truncated responses. All scheduled cases remain in the denominator.", '',
              f"The new condition has {new_summary['incorrect_record_acceptance_count']} contract-valid record responses where the provisional reference requires non-creation or clarification, and {new_summary['record_field_error_count']} record-field errors among responses with a matching record status. Invalid outputs are unclassified, not safe. All variants agree in {new_summary['all_variants_correct_clusters']}/12 source clusters.", '',
              f"Paired comparison against the old post-hoc diagnostic: {comparison['paired_against_old_posthoc']}. These are repeated responses to the same constructed cases, not independent observations or population estimates.", '',
              f"Median local HTTP response time: {saved['median_response_s']:.3f} seconds; observed range {saved['min_response_s']:.3f}-{saved['max_response_s']:.3f} seconds. Server-process peak working set: {saved['server_peak_working_set_bytes']/1048576:.1f} MiB. Runs were not interleaved or thermally controlled; I do not attribute timing differences solely to the JSON constraint.", '',
              'I do not infer correct interpretation from parseable JSON. I retain per-case raw outputs and paired scores so remaining interpretation failures can be examined. This does not establish a novel algorithm, unseen robustness or an aircraft capability.', '',
              'My next research gate is independent review of reference meanings and selection of a credible unseen distribution. A second pass by the same research assistant does not count as independent human annotation. I must resolve those limits before presenting these development scores as evaluation evidence.', '',
              'Evidence: `06_experiments/results/qwen06b_json_development_v0_1`; graph and input hashes: `05_figures/json_condition_v0_1`. Reproduce the summaries and graph with `compare_json_condition.py`; use a fresh run directory for any new inference pass.', '']
    if comparison['paired_against_old_posthoc']['new_only_correct'] == 0 and comparison['paired_against_old_posthoc']['old_posthoc_only_correct'] == 0:
        lines.insert(4, 'The same cases meet the full-response reference check in the new run and the old fence-removal diagnostic. Thus the JSON-only setting removes the raw syntax obstacle in this pass without improving full-response reference agreement. This is a bounded observation, not a claim that constrained decoding can never improve interpretation.\n')
    (ROOT / '03_notes/part_07_json_output_condition.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps(comparison, indent=2))


if __name__ == '__main__':
    main()
