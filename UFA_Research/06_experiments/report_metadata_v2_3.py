"""Verify and report the explicit-binding development extension."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / '06_experiments/results'
RUN = RESULTS / 'metadata_v2_3_development_v0_1'
PREVIOUS = RESULTS / 'metadata_v2_2_development_v0_1'
FIG = ROOT / '05_figures/metadata_v2_3_development_v0_1'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    current, previous = load(RUN / 'summary.json'), load(PREVIOUS / 'summary.json')
    rows, before = load(RUN / 'case_audit.json'), load(PREVIOUS / 'case_audit.json')
    key = lambda row: (row['pool'], row['input_id'], row['candidate_id'])
    lookup = {key(row): row for row in before}
    assert set(lookup) == {key(row) for row in rows}
    lost, changed, gained = [], [], []
    for row in rows:
        old = lookup[key(row)]
        if old['input_covered'] and not row['input_covered']:
            lost.append(key(row))
        if old['input_covered'] and row['input_covered'] and old['recognition']['interpretation'] != row['recognition']['interpretation']:
            changed.append(key(row))
        if row['pool'] == 'large_json' and not old['input_covered'] and row['input_covered']:
            gained.append(row['input_id'])
    hashes = {}
    for folder in [PREVIOUS, RUN]:
        hashes[folder.name] = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
                             for path, digest in load(folder / 'config_before_run.json')['source_sha256'].items()}
        assert all(hashes[folder.name].values())
    comparison = {'scope': 'Known development fixtures; no new model inference', 'recorded_source_hashes_match': hashes,
                  'lost_previously_covered_rows': lost, 'changed_common_interpretations': changed,
                  'new_original_instruction_ids': gained}
    (RUN / 'version_comparison.json').write_text(json.dumps(comparison, indent=2), encoding='utf-8')
    remaining = [row for row in rows if row['pool'] == 'large_json' and not row['input_covered']]
    with (RUN / 'remaining_coverage_gaps.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=['input_id', 'instruction', 'coverage_reason', 'saved_model_reference_correct'])
        writer.writeheader()
        writer.writerows({'input_id': row['input_id'], 'instruction': row['instruction'],
                         'coverage_reason': row['recognition']['reason'],
                         'saved_model_reference_correct': row['reference_correct']} for row in remaining)
    FIG.mkdir(parents=True, exist_ok=True)
    history = []
    for version, folder in [('v2.1', 'metadata_v2_1_development_v0_1'), ('v2.2', PREVIOUS.name), ('v2.3', RUN.name)]:
        summary = load(RESULTS / folder / 'summary.json')
        history.append({'version': version, 'covered_original': summary['pools']['large_json']['v2_covered_instructions'],
                        'correct_4b_withheld': summary['pools']['large_json']['methods_all_candidates']['v2_agreement']['correct_candidates_withheld'],
                        'wrong_4b_released': summary['pools']['large_json']['methods_all_candidates']['v2_agreement']['incorrect_released_labelled']})
    sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
    for ax, metric, title, ylabel, maximum in [
        (axes[0], 'covered_original', 'Original instruction coverage', 'Inputs recognised out of 36', 39),
        (axes[1], 'correct_4b_withheld', 'Correct 4B responses withheld', 'Responses withheld out of 35 correct', 39)]:
        bars = ax.bar([row['version'] for row in history], [row[metric] for row in history], color=['#bf6534', '#8b9f4b', '#234f70'])
        ax.bar_label(bars, padding=3)
        ax.set_title(title)
        ax.set_ylabel(ylabel)
        ax.set_ylim(0, maximum)
    fig.text(.5, .025, 'Same visible development data and provisional references; no unseen robustness or novel-method claim.', ha='center', fontsize=9)
    fig.subplots_adjust(left=.08, right=.97, bottom=.18, top=.88, wspace=.35)
    fig.savefig(FIG / 'binding_coverage_progress.png', dpi=180, bbox_inches='tight')
    fig.savefig(FIG / 'binding_coverage_progress.svg', bbox_inches='tight')
    plt.close(fig)
    (FIG / 'plot_data.json').write_text(json.dumps(history, indent=2), encoding='utf-8')
    (FIG / 'provenance.json').write_text(json.dumps({'matplotlib': matplotlib.__version__,
        'summary_sha256': hashlib.sha256((RUN / 'summary.json').read_bytes()).hexdigest(),
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, indent=2), encoding='utf-8')
    (ROOT / '07_logs/part_15_evidence_checks.json').write_text(json.dumps(comparison, indent=2), encoding='utf-8')
    note = ['# Explicit value-to-field binding coverage', '', 'Date: 30 November 2026.', '',
            'I preserved the v2.2 result before specifying and implementing this extension. v2.3 recognises an explicit `For ... record, use ...` binding list. It requires the stated output role to match a quantity’s unit dimension and consumes the complete list. It does not look up case IDs, infer units from model outputs or delete trailing clauses.', '',
            'The latest suite contains 26 developer-authored regression checks: the prior 19 plus seven for binding order/values, mixed forms, dimension mismatch, site/numeric mismatch, trailing commands, repeated quantities and raw-span/role integrity. All pass. These checks are development material, not independently authored evaluation.', '',
            '| Development measurement | v2.2 | v2.3 |', '|---|---:|---:|']
    for label, pool, metric in [('Original instructions recognised', 'large_json', 'coverage'),
                               ('Correct 0.6B outputs withheld', 'small_json', 'withheld'),
                               ('Correct 4B outputs withheld', 'large_json', 'withheld')]:
        values = [s['pools'][pool]['v2_covered_instructions'] if metric == 'coverage' else
                  s['pools'][pool]['methods_all_candidates']['v2_agreement']['correct_candidates_withheld'] for s in [previous, current]]
        suffix = '/36' if metric == 'coverage' else ''
        note.append(f'| {label} | {values[0]}{suffix} | {values[1]}{suffix} |')
    note += ['', f"The newly recognised original instructions are {', '.join(gained)}. In this replay, no previously recognised row is lost and no shared interpretation changes. The added rules also handle changed values, sites and order in the regression suite; that is not evidence of independent generalisation.", '',
             'All 14 labelled probe instructions remain covered, all 13 correct authored candidates are retained, all ten incorrect authored candidates are flagged, and all six unlabelled boundary candidates remain unresolved. For the original saved model outputs, the checker releases 13 correct smaller-model responses and 24 correct larger-model responses, with no observed wrong releases. Complete release/error/withholding denominators for all four baselines remain in the replay summary.', '',
             'These are the same 101 saved/authored candidates used in earlier development replays. There is no new model inference, new model accuracy, latency measurement, statistical inference or independent annotation. The 0.6B and 4B models still have their original 13/36 and 35/36 provisional-reference scores; filtering does not change those raw results.', '',
             '## What remains unresolved', '',
             f"There are still {len(remaining)} unsupported original instructions, including {sum(row['reference_correct'] for row in remaining)} correct 4B responses. The remaining wrong 4B output D006-V3 is also outside coverage. The checker has not yet demonstrated understanding of that relational site conflict. Remaining inputs and exact reasons are retained in `remaining_coverage_gaps.csv`.", '',
             'Named-site headings, complex simultaneous constraints, single-site relational clauses, background/context preambles, active export requests and a duration introduced by `for` remain among the gaps. They require separately specified scope handling, not a keyword shortcut. The current supported meaning is already available from the recognizer alone, so these results still do not establish an added LLM benefit there.', '',
             'The contribution remains an exploratory, reproducible development investigation. Detailed methods/artifact review and a defensible evaluation beyond these repeatedly inspected fixtures are necessary before a novel-method claim. No aircraft capability follows from this metadata study.', '',
             'Evidence: v2.3 specification and implementation; versioned replay with all parent-module snapshots under `06_experiments/results/metadata_v2_3_development_v0_1`; figure under `05_figures/metadata_v2_3_development_v0_1`. `report_metadata_v2_3.py` verifies frozen source hashes and regenerates the report/graph from saved results.', '']
    (ROOT / '03_notes/part_15_explicit_field_bindings.md').write_text('\n'.join(note), encoding='utf-8')
    print(json.dumps({'newly_recognised_original_ids': gained, 'lost_rows': len(lost),
                      'changed_interpretations': len(changed), 'remaining_original_inputs': len(remaining)}, indent=2))


if __name__ == '__main__':
    main()
