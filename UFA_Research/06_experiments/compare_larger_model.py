"""Summarise saved two-configuration development comparison; no output repair."""
import csv
import hashlib
import json
from pathlib import Path
import sys

from pilot_scoring import strict_json, summarise

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / '06_experiments/results'
SMALL = RESULTS / 'qwen06b_json_development_v0_1'
LARGE = RESULTS / 'qwen4b_json_development_v0_2'
FIG = ROOT / '05_figures/larger_model_development_v0_1'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def object_valid(row):
    if row.get('error'):
        return False
    try:
        return type(strict_json(row['raw_output'])) is dict
    except (ValueError, TypeError, OverflowError):
        return False


def main():
    refs = rows(ROOT / '04_data/development_pilot_v0_1/references.jsonl')
    reference_hash = hashlib.sha256((ROOT / '04_data/development_pilot_v0_1/references.jsonl').read_bytes()).hexdigest()
    original_hashes = load(RESULTS / 'parser_development_v0_1/run_metadata.json')['file_sha256']
    expected_reference_hash = next(value for path, value in original_hashes.items()
                                   if path.replace('\\', '/') == '04_data/development_pilot_v0_1/references.jsonl')
    assert reference_hash == expected_reference_hash, 'Reference labels changed from the original pilot'
    conditions = []
    for label, folder in [('Qwen3-0.6B Q8', SMALL), ('Qwen3-4B-Instruct-2507 Q4_K_M', LARGE)]:
        metadata = load(folder / 'run_metadata.json')
        hashes = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
                  for path, digest in metadata['file_sha256'].items()}
        assert all(hashes.values()), 'Recorded source bytes changed'
        before = load(folder / 'config_before_run.json')
        assert all(metadata[key] == value for key, value in before.items())
        predictions = rows(folder / 'predictions.jsonl')
        summary, details = summarise(predictions, refs)
        saved = load(folder / 'summary.json')
        assert all(saved[key] == value for key, value in summary.items())
        conditions.append({'label': label, 'summary': saved, 'details': details,
                           'json_object_count': sum(object_valid(row) for row in predictions),
                           'source_hashes_match': hashes})
    small, large = conditions
    inputs = {row['example_id']: row['instruction'] for row in rows(ROOT / '04_data/development_pilot_v0_1/inputs.jsonl')}
    predictions_by_id = {row['example_id']: row for row in rows(LARGE / 'predictions.jsonl')}
    references_by_id = {row['example_id']: row for row in refs}
    failures = [{'example_id': row['example_id'], 'instruction': inputs[row['example_id']],
                 'raw_output': predictions_by_id.get(row['example_id'], {}).get('raw_output'),
                 'provisional_expected': references_by_id[row['example_id']]['expected'],
                 'error': row['error']}
                for row in large['details'] if not row['semantic_correct']]
    (LARGE / 'failed_cases.json').write_text(json.dumps(failures, indent=2), encoding='utf-8')
    paired = []
    for first, second in zip(small['details'], large['details']):
        assert first['example_id'] == second['example_id']
        paired.append({'example_id': first['example_id'], 'case_id': first['case_id'], 'family': first['family'],
                       'small_correct': first['semantic_correct'], 'large_correct': second['semantic_correct'],
                       'large_contract_valid': second['format_valid'], 'large_error': second['error']})
    transitions = {'both_correct': sum(row['small_correct'] and row['large_correct'] for row in paired),
                   'large_only_correct': sum(not row['small_correct'] and row['large_correct'] for row in paired),
                   'small_only_correct': sum(row['small_correct'] and not row['large_correct'] for row in paired),
                   'neither_correct': sum(not row['small_correct'] and not row['large_correct'] for row in paired)}
    summary = {'scope': 'Same visible development cases; provisional references; configuration comparison, not causal size effect',
               'reference_sha256': reference_hash, 'conditions': conditions, 'paired_transitions': transitions}
    (LARGE / 'comparison.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    with (LARGE / 'paired_comparison.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(paired[0]))
        writer.writeheader()
        writer.writerows(paired)
    sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    FIG.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 5.2))
    metrics = [('JSON object', None), ('Contract valid', 'format_valid_count'),
               ('Status agrees', 'status_correct_count'), ('Full response agrees', 'semantic_correct_count')]
    plot_data = []
    for index, condition in enumerate(conditions):
        values = [condition['summary'][key] if key else condition['json_object_count'] for _, key in metrics]
        bars = ax.bar([pos + (index - .5) * .35 for pos in range(4)], values,
                      width=.33, label=condition['label'], color=['#bf6534', '#234f70'][index])
        ax.bar_label(bars, padding=3)
        plot_data.append({'condition': condition['label'], 'counts': dict(zip([label for label, _ in metrics], values))})
    ax.set_xticks(range(4), [label for label, _ in metrics])
    ax.set_ylim(0, 42)
    ax.set_ylabel('Responses out of 36 scheduled')
    ax.set_title('Two local configurations: fictional metadata development cases')
    ax.legend(loc='upper center', bbox_to_anchor=(.5, -.12), frameon=False)
    fig.text(.5, .025, 'Provisional labels; visible development cases; no aircraft or unseen-generalisation claim.', ha='center', fontsize=9)
    fig.subplots_adjust(bottom=.25, top=.89)
    fig.savefig(FIG / 'larger_model_comparison.png', dpi=180)
    fig.savefig(FIG / 'larger_model_comparison.svg')
    plt.close(fig)
    (FIG / 'plot_data.json').write_text(json.dumps(plot_data, indent=2), encoding='utf-8')
    paths = [SMALL / 'summary.json', LARGE / 'summary.json', LARGE / 'comparison.json', Path(__file__)]
    (FIG / 'provenance.json').write_text(json.dumps({'matplotlib': matplotlib.__version__,
        'source_sha256': {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}}, indent=2), encoding='utf-8')
    lines = ['# Approved larger-model development comparison', '', 'Date: 30 November 2026.', '',
             'I acquired the approved pinned third-party Q4_K_M GGUF and verified its complete SHA-256. I used the same CPU runtime and task contract as the smaller JSON-only condition. The separate protocol/configuration was saved before task inference. A separately logged unrelated feasibility request preceded the main run; it is excluded from task scores/timing.', '',
             '| Condition | JSON object | Contract valid | Status agrees | Full response agrees |', '|---|---:|---:|---:|---:|']
    for condition in conditions:
        s = condition['summary']
        lines.append(f"| {condition['label']} | {condition['json_object_count']}/36 | {s['format_valid_count']}/36 | {s['status_correct_count']}/36 | {s['semantic_correct_count']}/36 |")
    lines += ['', f'Paired case transitions: {transitions}. Variants are related; I do not treat 36 rows as 36 independent scenarios. References remain provisional and all cases are development material.', '',
              '| Condition | Median response (s) | Observed range (s) | Server-process peak working set (MiB) |', '|---|---:|---:|---:|']
    for condition in conditions:
        s = condition['summary']
        lines.append(f"| {condition['label']} | {s['median_response_s']:.3f} | {s['min_response_s']:.3f}–{s['max_response_s']:.3f} | {s['server_peak_working_set_bytes']/1048576:.1f} |")
    s = large['summary']
    lines += ['', f"The larger run has {s['received_predictions']}/36 received predictions, {s['runtime_or_missing_failures']} runtime/missing failures and {s['truncated_responses']} truncated responses. All scheduled cases remain in scoring. All variants agree with references in {s['all_variants_correct_clusters']}/12 clusters. Among contract-valid outputs, {s['incorrect_record_acceptance_count']} record responses conflict with non-record references; {s['record_field_error_count']} responses with matching record status have field errors. Invalid outputs are not classified as safe.", '',
              'Weight repacking is disabled only for the larger configuration after a separately retained memory-limited feasibility attempt. The model revision, instruction tuning, embedded template and quantisation also change along with parameter count. Any observed difference belongs to these configurations, not an isolated size effect. The desktop runs are sequential, with uncontrolled power/thermal/background conditions. Process memory is not total system memory; memory thresholds do not prove absence of paging. Timings are descriptive local HTTP measurements, not aircraft deadlines or energy measurements.', '',
              'The parser already matches all 36 development references. A higher model score would not by itself justify an LLM, establish novelty or validate references. No independently authored unseen test set or independent human annotation is available. I retain those limits rather than presenting these results as a solved aircraft-development limitation.', '',
              'Evidence is under `06_experiments/results/qwen4b_feasibility_v0_2` and `qwen4b_json_development_v0_2`. Model weights stay in the ignored local runtime directory. Source hashes, raw responses, saved template/properties, pre-run configuration, server logs, paired CSV and figure provenance are retained. `compare_larger_model.py` regenerates this report and graph from saved outputs without inference.', '']
    lines += ['## Remaining failed cases', '']
    for failure in failures:
        lines += [f"### {failure['example_id']}", '', failure['instruction'], '',
                  'Saved output:', '', '```json', failure['raw_output'] or '(missing)', '```', '',
                  'Provisional reference:', '', '```json', json.dumps(failure['provisional_expected'], indent=2), '```', '']
    lines += ['I inspected D006-V3 directly: the model chooses ALPHA although the instruction explicitly requires incompatible ALPHA and BRAVO values with no precedence. The contract calls for clarification, so valid JSON does not eliminate this interpretation failure. The other two variants of that source case meet the reference check; the cluster therefore fails all-variant agreement. This is an observed development counterexample, not a general contradiction-handling failure rate.', '']
    (ROOT / '03_notes/part_10_larger_model_comparison.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps({'paired_transitions': transitions, 'large_summary': s}, indent=2))


if __name__ == '__main__':
    main()
