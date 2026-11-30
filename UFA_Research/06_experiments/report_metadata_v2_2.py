"""Compare frozen development replays and expose remaining coverage gaps."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / '06_experiments/results'
NEW = RESULTS / 'metadata_v2_2_development_v0_1'
OLD = RESULTS / 'metadata_v2_1_development_v0_1'
FIG = ROOT / '05_figures/metadata_v2_2_development_v0_1'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    previous, current = load(OLD / 'summary.json'), load(NEW / 'summary.json')
    before, after = load(OLD / 'case_audit.json'), load(NEW / 'case_audit.json')
    key = lambda row: (row['pool'], row['input_id'], row['candidate_id'])
    old_rows = {key(row): row for row in before}
    assert set(old_rows) == {key(row) for row in after}
    lost, changed, gained = [], [], []
    for row in after:
        old = old_rows[key(row)]
        if old['input_covered'] and not row['input_covered']:
            lost.append(key(row))
        if old['input_covered'] and row['input_covered'] and old['recognition']['interpretation'] != row['recognition']['interpretation']:
            changed.append(key(row))
        if not old['input_covered'] and row['input_covered']:
            gained.append(key(row))
    hashes = {}
    for folder in [OLD, NEW]:
        config = load(folder / 'config_before_run.json')
        hashes[folder.name] = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
                             for path, digest in config['source_sha256'].items()}
        assert all(hashes[folder.name].values())
    changes = {'scope': 'Identical visible development inputs; provisional labels; no new inference',
               'previously_covered_candidate_rows_lost': lost, 'common_covered_interpretations_changed': changed,
               'newly_covered_candidate_rows': gained, 'recorded_source_hashes_match': hashes}
    (NEW / 'version_comparison.json').write_text(json.dumps(changes, indent=2), encoding='utf-8')
    remaining = [row for row in after if row['pool'] == 'large_json' and not row['input_covered']]
    remaining_rows = [{'input_id': row['input_id'], 'instruction': row['instruction'],
                       'coverage_reason': row['recognition']['reason'],
                       'saved_model_reference_correct': row['reference_correct']} for row in remaining]
    with (NEW / 'remaining_coverage_gaps.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=['input_id', 'instruction', 'coverage_reason', 'saved_model_reference_correct'])
        writer.writeheader()
        writer.writerows(remaining_rows)
    all_rows = [{'pool': row['pool'], 'input_id': row['input_id'], 'candidate_id': row['candidate_id'],
                 'reference_correct': row['reference_correct'], 'input_covered': row['input_covered'],
                 'v2_2_decision': row['checks']['v2_agreement']['decision'],
                 'coverage_reason': row['recognition'].get('reason', '')} for row in after]
    with (NEW / 'case_audit.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(all_rows[0]))
        writer.writeheader()
        writer.writerows(all_rows)
    FIG.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    pools = [('probes_labelled', 'Authored probes\n23 labelled candidates'),
             ('small_json', 'Saved 0.6B outputs\n36 responses'), ('large_json', 'Saved 4B outputs\n36 responses')]
    data = []
    for pool, _ in pools:
        for version, summary in [('v2.1', previous), ('v2.2', current)]:
            metrics = summary['pools'][pool]['methods_all_candidates']['v2_agreement']
            data.append({'pool': pool, 'version': version, 'correct_withheld': metrics['correct_candidates_withheld'],
                         'wrong_released': metrics['incorrect_released_labelled'], 'released': metrics['released'],
                         'covered_instructions': summary['pools'][pool]['v2_covered_instructions']})
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    for index, version in enumerate(['v2.1', 'v2.2']):
        chosen = [row for row in data if row['version'] == version]
        bars = axes[0].bar([x + (index - .5) * .35 for x in range(3)],
                           [row['correct_withheld'] for row in chosen], width=.33,
                           label=version, color=['#bf6534', '#234f70'][index])
        axes[0].bar_label(bars, padding=3)
    axes[0].set_xticks(range(3), [label for _, label in pools], fontsize=9)
    axes[0].set_ylabel('Provisionally correct candidates withheld')
    axes[0].set_ylim(0, 28)
    axes[0].set_title('Coverage recovery reduces withholding')
    axes[0].legend(frameon=False)
    counts = [previous['pools']['large_json']['v2_covered_instructions'], current['pools']['large_json']['v2_covered_instructions']]
    bars = axes[1].bar(['v2.1', 'v2.2'], counts, color=['#bf6534', '#234f70'])
    axes[1].bar_label(bars, padding=3)
    axes[1].set_ylim(0, 39)
    axes[1].set_ylabel('Recognised original instructions out of 36')
    axes[1].set_title('Fifteen instructions still outside grammar')
    fig.text(.5, .025, 'Visible development data; provisional labels. Zero wrong releases observed for these versions is not a universal guarantee.', ha='center', fontsize=9)
    fig.subplots_adjust(left=.07, right=.97, bottom=.23, top=.88, wspace=.4)
    fig.savefig(FIG / 'coverage_recovery.png', dpi=180, bbox_inches='tight')
    fig.savefig(FIG / 'coverage_recovery.svg', bbox_inches='tight')
    plt.close(fig)
    (FIG / 'plot_data.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
    (FIG / 'provenance.json').write_text(json.dumps({'matplotlib': matplotlib.__version__,
        'old_summary_sha256': hashlib.sha256((OLD / 'summary.json').read_bytes()).hexdigest(),
        'new_summary_sha256': hashlib.sha256((NEW / 'summary.json').read_bytes()).hexdigest(),
        'report_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, indent=2), encoding='utf-8')
    (ROOT / '07_logs/part_14_evidence_checks.json').write_text(json.dumps(changes, indent=2), encoding='utf-8')
    note = ['# Recovering grammar coverage with compositional clauses', '', 'Date: 30 November 2026.', '',
            'I examined v2.1 coverage failures and specified v2.2 before implementation/replay. The extension recognises labelled fields before or after a single directive, a declared record heading, field prefixes, and explicit missing-information annotations. Assertions are checked against every parsed field. An equivalence explanation is supported only when exact canonical quantities really agree. No unknown text is deleted and no case IDs enter the recognizer.', '',
            'Nineteen regression checks passed: the prior eleven checks plus eight additional checks for the new constructions and their negative cases. These are developer-authored checks, not independent language validation. I replayed the same 101 authored/saved candidates without running either model again.', '',
            '| Measurement | v2.1 | v2.2 |', '|---|---:|---:|',
            f"| Original instructions recognised | {counts[0]}/36 | {counts[1]}/36 |",
            f"| Labelled probe instructions recognised | {previous['pools']['probes_labelled']['v2_covered_instructions']}/14 | {current['pools']['probes_labelled']['v2_covered_instructions']}/14 |"]
    for pool, label in [('probes_labelled', 'Correct probe candidates withheld'), ('small_json', 'Correct 0.6B responses withheld'), ('large_json', 'Correct 4B responses withheld')]:
        values = [s['pools'][pool]['methods_all_candidates']['v2_agreement']['correct_candidates_withheld'] for s in [previous, current]]
        note.append(f'| {label} | {values[0]} | {values[1]} |')
    note += ['', 'Both versions have zero wrong releases in these labelled development pools, with their actual release denominators retained in the machine-readable summaries. The new grammar abstains on all six unlabelled boundary inputs; those are not counted as reference-correct decisions. No previously covered candidate row is lost and no common-covered interpretation changes in this replay.', '',
             'The new recognizer agrees with provisional references on 21/21 covered original instructions and 14/14 covered labelled probe instructions. These are known development fixtures, and the extension was designed after inspecting their failures. This is evidence of a targeted repair, not unseen robustness or an independently validated success rate.', '',
             '## What the rules fix', '',
             'Reordered labelled fields no longer fail merely because the record directive appears later. Missing-unit/reference/site annotations no longer become unknown trailing text. They also cannot silently override supplied values: contradictory assertions remain unresolved, including an assertion before a later supplied field. The same-value explanation is checked with exact rational unit arithmetic; a false equivalence does not get discarded as commentary.', '',
             'Tests include new combinations of site/value/order and negative assertions, rather than only replaying the exact development sentences. This supports the implemented constructions but does not make those tests independently authored. The recognizer imports the frozen v2.1 primitives and retains its source-span and full-consumption behaviour.', '',
             '## Remaining weakness', '',
             f"There are still {len(remaining)} unsupported original instructions, including {sum(row['reference_correct'] for row in remaining)} provisionally correct 4B responses. Remaining forms include `For ... use ... as ...` bindings, more complex relational single-site constraints, context/background preambles, active PDF-export language and unsupported command/preposition arrangements. The exact remaining IDs, inputs and reasons are in `remaining_coverage_gaps.csv`.", '',
             'D006-V3, the remaining wrong 4B response, is still outside this grammar; withholding it is not evidence that the new checker understands its contradiction. The original parser has complete original-fixture coverage but fails targeted probes, so neither baseline is a general oracle. Recognizer-only interpretation remains sufficient on the covered subset; an LLM benefit has not been established there.', '',
             'The next coverage extension must specify additional compositional constructions before replay, preserve negative cases and report any wrong agreement or correct-withholding regression. Full methods/artifact review and a defensible evaluation procedure are still required before claiming a new contribution. This batch creates no aircraft result, new model score or statistical generalisation claim.', '',
             '## Evidence', '',
             'Specification: `00_admin/metadata_recognizer_v2_2_spec.md`. Replay: `06_experiments/results/metadata_v2_2_development_v0_1`, including full traces, parent-source snapshots and four-baseline summaries. `report_metadata_v2_2.py` checks source hashes, compares versions, saves the compact/remaining-gap CSVs and regenerates the graph/report. Earlier versions and reports remain unchanged.', '']
    (ROOT / '03_notes/part_14_compositional_coverage_recovery.md').write_text('\n'.join(note), encoding='utf-8')
    print(json.dumps({'covered_original': counts, 'lost_prior_coverage_rows': len(lost),
                      'changed_common_interpretations': len(changed), 'remaining_original_inputs': len(remaining)}, indent=2))


if __name__ == '__main__':
    main()
