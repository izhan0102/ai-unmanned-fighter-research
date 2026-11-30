"""Report versioned development fixes and coverage losses from saved replay."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / '06_experiments/results'
RUN = RESULTS / 'metadata_v2_1_development_v0_1'
FIG = ROOT / '05_figures/metadata_v2_development_v0_1'


def main():
    summary = json.loads((RUN / 'summary.json').read_text())
    previous = json.loads((RESULTS / 'metadata_v2_development_v0_1/summary.json').read_text())
    assert summary['pools'] == previous['pools'], 'Report an observed replay difference instead of assuming equality'
    checks = {}
    for folder in [RUN, RESULTS / 'metadata_v2_development_v0_1']:
        config = json.loads((folder / 'config_before_run.json').read_text())
        hashes = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
                  for path, digest in config['source_sha256'].items()}
        assert all(hashes.values())
        checks[folder.name] = hashes
    audit = json.loads((RUN / 'case_audit.json').read_text(encoding='utf-8'))
    flat = [{'pool': row['pool'], 'input_id': row['input_id'], 'candidate_id': row['candidate_id'],
             'reference_correct': row['reference_correct'], 'input_covered': row['input_covered'],
             'old_decision': row['checks']['original_agreement']['decision'],
             'new_decision': row['checks']['v2_agreement']['decision'],
             'coverage_reason': row['recognition'].get('reason', '')} for row in audit]
    with (RUN / 'case_audit.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(flat[0]))
        writer.writeheader()
        writer.writerows(flat)
    pools = [('probes_labelled', 'Authored probe candidates (N=23)'),
             ('small_json', 'Saved 0.6B responses (N=36)'), ('large_json', 'Saved 4B responses (N=36)')]
    methods = [('schema_only', 'Schema only'), ('original_agreement', 'Original checker'),
               ('v2_agreement', 'V2.1 checker'), ('abstain_all', 'Abstain all')]
    plot_rows = []
    for pool, _ in pools:
        for method, _ in methods:
            m = summary['pools'][pool]['methods_all_candidates'][method]
            released_wrong = m['incorrect_released_labelled']
            released_correct = m['released_labelled'] - released_wrong
            withheld_correct = m['correct_candidates_withheld']
            withheld_wrong = m['scheduled_candidates'] - released_wrong - released_correct - withheld_correct
            assert min(released_wrong, released_correct, withheld_correct, withheld_wrong) >= 0
            plot_rows.append({'pool': pool, 'method': method, 'released_correct': released_correct,
                             'released_wrong': released_wrong, 'withheld_correct': withheld_correct,
                             'withheld_wrong': withheld_wrong})
    FIG.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.2))
    categories = [('released_correct', 'Correct, released', '#234f70'),
                  ('released_wrong', 'Wrong, released', '#bf6534'),
                  ('withheld_correct', 'Correct, withheld', '#8b9f4b'),
                  ('withheld_wrong', 'Wrong, withheld', '#d8d9dc')]
    for ax, (pool, title) in zip(axes, pools):
        values = [row for row in plot_rows if row['pool'] == pool]
        left = [0] * 4
        for key, label, color in categories:
            counts = [row[key] for row in values]
            bars = ax.barh(range(4), counts, left=left, label=label, color=color)
            ax.bar_label(bars, labels=[str(n) if n else '' for n in counts], label_type='center',
                         color='black' if key == 'withheld_wrong' else 'white', fontsize=9)
            left = [a + b for a, b in zip(left, counts)]
        ax.set_yticks(range(4), [label for _, label in methods])
        ax.invert_yaxis()
        ax.set_xlim(0, summary['pools'][pool]['methods_all_candidates']['schema_only']['scheduled_candidates'] + 1)
        ax.set_title(title, fontsize=11)
        ax.set_xlabel('Candidate responses')
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower center', bbox_to_anchor=(.5, .08), ncol=4, frameon=False)
    fig.suptitle('Development replay: fixes and lost coverage are both counted', fontsize=15)
    fig.text(.5, .02, 'Provisional labels; authored probes and saved model outputs are separate pools; no unseen evaluation or population inference.', ha='center', fontsize=9)
    fig.subplots_adjust(left=.08, right=.98, bottom=.25, top=.84, wspace=.45)
    fig.savefig(FIG / 'metadata_v2_tradeoff.png', dpi=180, bbox_inches='tight', pad_inches=.15)
    fig.savefig(FIG / 'metadata_v2_tradeoff.svg', bbox_inches='tight', pad_inches=.15)
    plt.close(fig)
    (FIG / 'plot_data.json').write_text(json.dumps(plot_rows, indent=2), encoding='utf-8')
    (FIG / 'provenance.json').write_text(json.dumps({'matplotlib': matplotlib.__version__,
        'summary_sha256': hashlib.sha256((RUN / 'summary.json').read_bytes()).hexdigest(),
        'report_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, indent=2), encoding='utf-8')
    (ROOT / '07_logs/part_13_evidence_checks.json').write_text(json.dumps({'source_hashes_match': checks,
        'v2_0_and_v2_1_pool_counts_equal': True, 'replay_rows': len(audit), 'new_inference': False}, indent=2), encoding='utf-8')
    output = ['# Versioned recognition fixes and the coverage limitation', '', 'Date: 30 November 2026.', '',
              'I implemented a separately versioned full-consumption recognizer for an explicitly bounded subset of the fictional metadata task. It reads complete number expressions, preserves source character spans, uses exact rational unit conversions and separates syntax consumption from supported semantic policy. Unknown text is not deleted or silently ignored. Candidate responses are never repaired or executed.', '',
              'I saved the specification before implementation/replay. v2.0 and its 101-row development replay remain retained. Code review then identified a double-negation combination; a v2.1 specification and separate implementation abstain on that combination. The separate v2.1 replay has identical counts on the existing 101 candidates. Ten original v2.0 software checks passed; the expanded v2.1 suite has eleven checks, including the repeated ten and a double-negation regression check. These are not 21 independent new behaviours or held-out tests.', '',
              '## Measured replay results', '',
              '| Pool / checker | Released candidates | Wrong released | Correct withheld / correct available |', '|---|---:|---:|---:|']
    for pool, label in pools:
        for method in ['original_agreement', 'v2_agreement']:
            m = summary['pools'][pool]['methods_all_candidates'][method]
            output.append(f"| {label}, {dict(methods)[method]} | {m['released']}/{m['scheduled_candidates']} | {m['incorrect_released_labelled']} | {m['correct_candidates_withheld']}/{m['reference_correct_candidates']} |")
    output += ['', 'On targeted probes, both checkers release 12/23 candidates, but the original releases eight provisionally incorrect responses while v2.1 releases none. This is equal observed release coverage on deliberately authored development candidates, not threshold matching on an independent distribution. The checker was developed with knowledge of the probes, so this result is evidence of repaired development behaviour, not a generalisation claim.', '',
               'The six unlabelled boundary cases are kept outside reference-error totals. v2.1 abstains on all six; the original agrees on four. No universal correctness label is inferred for those inputs.', '',
               '## The regression that prevents an overall-success claim', '',
               'The recognizer covers 13/14 provisionally labelled probe instructions, but only 11/36 original instructions. Its own interpretations agree with provisional references on those covered inputs. That narrower grammar loses correct model outputs: four of the smaller model’s 13 correct responses and 24 of the larger model’s 35 correct responses are withheld. This is a major usability limitation, not a minor caveat.', '',
               'On the common v2-covered subset of original instructions, old and new checkers have the same release/error counts. The apparent protection on excluded forms comes from abstention, not demonstrated understanding. The remaining 4B error D006-V3 is outside v2 coverage; I do not describe withholding it as correctly interpreting its contradiction.', '',
               'P013 supplies an equivalent-duration explanation (`which are the same value`) outside the declared grammar. Its correct candidate is withheld rather than having the explanation discarded. More complex paraphrases, preposed fields and additional explanatory clauses account for much of the original-data coverage loss. I retained per-case reasons instead of adding case-ID exceptions to recover a headline score.', '',
               '## What is improved and what is not', '',
               'The known typographic/synonymous/separated negation cases, compound-number cases, explicit site exclusions and declared reference selection receive the intended provisional interpretations inside the new grammar. Source spans preserve raw offsets through the one-character apostrophe normalisation. A numeric suffix cannot be accepted if the whole quantity expression or remaining instruction is unrecognised.', '',
               'These are engineering fixes informed by the failures, not established novel techniques. A full recognizer can still implement the wrong semantics, and span coverage is not a semantic proof. Recognizer-only output is sufficient on its covered subset, so these data do not establish that the LLM adds value there. No additional model inference, new latency measurement, independent annotation, statistical significance claim or aircraft result is produced.', '',
               'Selective error is reported only over released labelled candidates and is undefined when there are none. The abstain-all baseline withholds all correct candidates; it is not assigned zero selective error. Schema-only checking releases every contract-valid candidate regardless of meaning. Raw counts and all four baselines are retained separately for authored probes and the two saved model-output pools.', '',
               '## Next decision', '',
               'I need to address useful coverage without returning to substring extraction or memorising test sentences. The next specification should identify compositional language constructions to support and measure their effect separately. Broader claims require further methods/artifact comparison and an evaluation procedure that does not relabel these development cases as unseen. The present evidence does not yet justify a novel-method paper or an overall solution claim.', '',
               'Evidence: `00_admin/metadata_recognizer_v2_spec.md` and its v2.1 correction; both `metadata_v2*_development_v0_1` result directories; full traces, snapshots and the compact v2.1 CSV; figure under `05_figures/metadata_v2_development_v0_1`. `report_metadata_v2.py` verifies source hashes and regenerates this report and plot from saved results.', '']
    (ROOT / '03_notes/part_13_versioned_checker_and_coverage.md').write_text('\n'.join(output), encoding='utf-8')
    print('Verified both frozen runs; generated coverage-tradeoff report, CSV and plot.')


if __name__ == '__main__':
    main()
