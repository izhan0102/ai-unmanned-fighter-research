"""Record relational-constraint development repairs without changing model scores."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / '06_experiments/results'
RUN = RESULTS / 'metadata_v2_4_development_v0_1'
OLD = RESULTS / 'metadata_v2_3_development_v0_1'
FIG = ROOT / '05_figures/metadata_v2_4_development_v0_1'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def main():
    current, previous = load(RUN / 'summary.json'), load(OLD / 'summary.json')
    rows, before = load(RUN / 'case_audit.json'), load(OLD / 'case_audit.json')
    key = lambda row: (row['pool'], row['input_id'], row['candidate_id'])
    old = {key(row): row for row in before}
    assert set(old) == {key(row) for row in rows}
    hashes = {}
    for folder in [OLD, RUN]:
        hashes[folder.name] = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
                             for path, digest in load(folder / 'config_before_run.json')['source_sha256'].items()}
        assert all(hashes[folder.name].values())
    lost = [key(row) for row in rows if old[key(row)]['input_covered'] and not row['input_covered']]
    changed = [key(row) for row in rows if old[key(row)]['input_covered'] and row['input_covered']
               and old[key(row)]['recognition']['interpretation'] != row['recognition']['interpretation']]
    gained = [row['input_id'] for row in rows if row['pool'] == 'large_json' and row['input_covered'] and not old[key(row)]['input_covered']]
    failure = next(row for row in rows if row['pool'] == 'large_json' and row['input_id'] == 'D006-V3')
    comparison = {'scope': 'Same 101 saved/authored development candidates; no new inference',
                  'source_hashes_match': hashes, 'lost_previously_covered_rows': lost,
                  'changed_common_interpretations': changed, 'new_original_ids': gained,
                  'known_4b_conflict': {'input_id': failure['input_id'], 'instruction': failure['instruction'],
                      'saved_raw_output': failure['raw_output'], 'reference_correct': failure['reference_correct'],
                      'recognition': failure['recognition'], 'checker': failure['checks']['v2_agreement']}}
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
    for version in ['2_1', '2_2', '2_3', '2_4']:
        summary = load(RESULTS / f'metadata_v{version}_development_v0_1/summary.json')
        metrics = summary['pools']['large_json']['methods_all_candidates']['v2_agreement']
        history.append({'version': 'v' + version.replace('_', '.'),
                        'covered_original': summary['pools']['large_json']['v2_covered_instructions'],
                        'correct_4b_withheld': metrics['correct_candidates_withheld'],
                        'wrong_4b_released': metrics['incorrect_released_labelled']})
    sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.7))
    for ax, metric, title, label in [
        (axes[0], 'covered_original', 'Original input coverage', 'Recognised instructions out of 36'),
        (axes[1], 'correct_4b_withheld', 'Correct 4B responses withheld', 'Withheld responses out of 35 correct')]:
        bars = ax.bar([row['version'] for row in history], [row[metric] for row in history],
                      color=['#bf6534', '#8b9f4b', '#7398ac', '#234f70'])
        ax.bar_label(bars, padding=3)
        ax.set_ylim(0, 39)
        ax.set_title(title)
        ax.set_ylabel(label)
    fig.text(.5, .025, 'Known development data; provisional references; targeted repairs are not independent or unseen validation.', ha='center', fontsize=9)
    fig.subplots_adjust(left=.08, right=.97, bottom=.18, top=.88, wspace=.35)
    fig.savefig(FIG / 'relational_coverage_progress.png', dpi=180, bbox_inches='tight')
    fig.savefig(FIG / 'relational_coverage_progress.svg', bbox_inches='tight')
    plt.close(fig)
    (FIG / 'plot_data.json').write_text(json.dumps(history, indent=2), encoding='utf-8')
    (FIG / 'provenance.json').write_text(json.dumps({'matplotlib': matplotlib.__version__,
        'summary_sha256': hashlib.sha256((RUN / 'summary.json').read_bytes()).hexdigest(),
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, indent=2), encoding='utf-8')
    (ROOT / '07_logs/part_16_evidence_checks.json').write_text(json.dumps({
        'source_hashes_match': hashes, 'lost_previously_covered_rows': lost,
        'changed_common_interpretations': changed, 'known_conflict_checker_decision': failure['checks']['v2_agreement']['decision']
    }, indent=2), encoding='utf-8')
    note = ['# Relational single-site requirements', '', 'Date: 30 November 2026.', '',
            'I specified and implemented simultaneous requirements on the fictional single-site record field. The parser retains explicit required-site roles and constraint spans; distinct required values produce site_conflict clarification. Equal repeats do not automatically conflict. An explicit assertion that equal values are incompatible is unresolved. Alternatives and revision language are not silently converted into simultaneous constraints.', '',
            'The latest regression suite has 34 checks: the prior 26 plus eight tests of the new constructions and their negative cases. All pass. The additional cases use changed sites, quantities and field order as well as equal values, alternatives, revisions, negated requirements and unbound annotations. These remain developer-authored checks.', '',
            '| Development replay measurement | v2.3 | v2.4 |', '|---|---:|---:|']
    for label, metric in [('Original instructions recognised', 'coverage'), ('Correct 4B responses released', 'released'), ('Correct 4B responses withheld', 'withheld')]:
        values = []
        for summary in [previous, current]:
            pool = summary['pools']['large_json']
            m = pool['methods_all_candidates']['v2_agreement']
            values.append(pool['v2_covered_instructions'] if metric == 'coverage' else
                          m['released'] - m['incorrect_released_labelled'] if metric == 'released' else m['correct_candidates_withheld'])
        note.append(f'| {label} | {values[0]} | {values[1]} |')
    note += ['', f"Newly recognised instructions: {', '.join(gained)}. No previously covered row is lost and no common-covered interpretation changes in this replay. All 13 correct smaller-model responses remain released; all 14 labelled probe instructions remain covered; the six unlabelled boundary cases remain unresolved. There are no observed wrong releases in these labelled pools, with actual denominators retained in the summaries.", '',
             '## The known 4B failure is now interpreted, not merely excluded', '',
             'D006-V3 requires ALPHA and BRAVO as incompatible values for one site field and states that neither supersedes the other. The saved model output chooses ALPHA. Earlier grammar versions left the input unresolved. v2.4 produces the provisional expected site_conflict clarification and flags the saved output as covered_disagreement. The full instruction, raw model response, source trace and checker decision are retained in the version-comparison file.', '',
             'This is a repair designed with knowledge of the failure, not a new held-out discovery. The model output is not repaired or replaced, and its raw 35/36 score is unchanged. The original fitted parser also flags this known conflict; v2.4 is not the first system to detect it.', '',
             '## Remaining limits and next evidence gate', '',
             f"Nine original instructions remain outside the grammar; all nine saved 4B responses match their provisional references but are withheld. Their inputs/reasons are listed in remaining_coverage_gaps.csv. Remaining groups include context preambles, active export requests, named-site headings, simultaneous-duration language and a duration introduced by for. Broad language understanding is not established.", '',
             'The same 101 authored/saved candidates have been reused throughout development. More patches that improve those scores would still not demonstrate unseen robustness. Before interpreting the method as a contribution, I need to freeze a scope, compare the closest published methods/artifacts in detail, and define a separate construction-based stress evaluation with explicit limits. Construction-defined synthetic labels can test a declared formal language; they do not constitute independent natural-language annotation.', '',
             'Recognizer-only output remains sufficient within its covered subset, so the evidence still does not establish an added LLM benefit there. No new inference, runtime benchmark, statistical generalisation, formal correctness proof or aircraft capability is claimed.', '',
             'Evidence: v2.4 specification and modules; `metadata_v2_4_development_v0_1` replay with all parent snapshots; source-hash checks, known-failure trace, remaining-gap CSV and graph. The report script regenerates the report and figure from saved outputs, preserving earlier versions.', '']
    (ROOT / '03_notes/part_16_relational_site_constraints.md').write_text('\n'.join(note), encoding='utf-8')
    print(json.dumps({'new_original_ids': gained, 'remaining': len(remaining),
                      'lost_rows': len(lost), 'changed_interpretations': len(changed),
                      'known_conflict': failure['checks']['v2_agreement']['check']}, indent=2))


if __name__ == '__main__':
    main()
