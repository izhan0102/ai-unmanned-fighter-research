"""Verify finite stress evidence and report construction limits beside results."""
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path
import sys

from run_frozen_stress import metrics

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / '04_data/frozen_stress_v0_1'
RUN = ROOT / '06_experiments/results/frozen_stress_v0_1'
FIG = ROOT / '05_figures/frozen_stress_v0_1'


def load(path):
    return json.loads(path.read_text(encoding='utf-8'))


def lines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def main():
    summary, config, provenance = load(RUN / 'summary.json'), load(RUN / 'config_before_run.json'), load(DATA / 'provenance.json')
    hashes = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == value
              for path, value in config['source_sha256'].items()}
    assert all(hashes.values())
    assert all(hashlib.sha256((DATA / name).read_bytes()).hexdigest() == value for name, value in config['input_sha256'].items())
    assert all(hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == value
               for path, value in load(ROOT / '00_admin/frozen_candidate_v2_4.json')['source_sha256'].items())
    decisions, cases = lines(RUN / 'candidate_decisions.jsonl'), lines(RUN / 'case_recognitions.jsonl')
    assert len(decisions) == summary['candidate_rows'] == provenance['candidate_rows']
    assert len(cases) == summary['input_cases'] == provenance['unique_cases']
    labelled = [row for row in decisions if row['reference_correct'] is not None]
    boundary = [row for row in decisions if row['reference_correct'] is None]
    methods = [('schema_only', 'Schema only'), ('original_agreement', 'Original checker'),
               ('frozen_v2_4', 'Frozen v2.4'), ('abstain_all', 'Abstain all')]
    for method, _ in methods:
        assert metrics(labelled, method) == summary['labelled_candidate_methods'][method]
        assert metrics(boundary, method) == summary['boundary_candidate_methods'][method]
    family_rows = []
    for family, values in summary['per_family'].items():
        family_rows.append({'family': family, 'unique_cases': values['cases'], 'covered': values['covered'],
                            'reference_agreement': values['reference_agreement'],
                            'frozen_wrong_labelled_releases': values['candidate_methods']['frozen_v2_4']['incorrect_released_labelled'],
                            'frozen_correct_withheld': values['candidate_methods']['frozen_v2_4']['correct_withheld']})
    with (RUN / 'per_family.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(family_rows[0])); writer.writeheader(); writer.writerows(family_rows)
    wrong_old = [row for row in labelled if not row['reference_correct'] and row['decisions']['original_agreement'] == 'agrees_with_baseline']
    evidence = {'source_hashes_match': hashes, 'input_hashes_match': True, 'frozen_candidate_unchanged': True,
                'candidate_metrics_recomputed': True, 'case_rows': len(cases), 'candidate_rows': len(decisions),
                'original_wrong_release_mutations': dict(Counter(row['candidate_id'] for row in wrong_old)),
                'original_wrong_release_families': dict(Counter(row['family'] for row in wrong_old))}
    (ROOT / '07_logs/part_17_evidence_checks.json').write_text(json.dumps(evidence, indent=2), encoding='utf-8')
    FIG.mkdir(parents=True, exist_ok=True)
    plot_data = [{'method': method, 'label': label, **summary['labelled_candidate_methods'][method]} for method, label in methods]
    sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.9))
    for ax, key, title, ylabel in [
        (axes[0], 'incorrect_released_labelled', 'Incorrect candidates allowed through', 'Count out of 1,290 supplied incorrect candidates'),
        (axes[1], 'correct_withheld', 'Correct candidates withheld', 'Count out of 390 constructed correct candidates')]:
        values = [row[key] for row in plot_data]
        bars = ax.bar(range(4), values, color=['#b9bec2', '#bf6534', '#234f70', '#8b9f4b'])
        ax.bar_label(bars, padding=3)
        ax.set_xticks(range(4), ['Schema\nonly', 'Original\nchecker', 'Frozen\nv2.4', 'Abstain\nall'])
        ax.set_ylim(0, max(values) * 1.15)
        ax.set_title(title)
        ax.set_ylabel(ylabel)
    fig.text(.5, .025, 'Finite synthetic constructions and authored mutations; common authorship; not LLM error rates or independent language validation.', ha='center', fontsize=8.5)
    fig.subplots_adjust(left=.08, right=.97, bottom=.22, top=.87, wspace=.36)
    fig.savefig(FIG / 'frozen_stress_outcomes.png', dpi=180, bbox_inches='tight')
    fig.savefig(FIG / 'frozen_stress_outcomes.svg', bbox_inches='tight')
    plt.close(fig)
    (FIG / 'plot_data.json').write_text(json.dumps(plot_data, indent=2), encoding='utf-8')
    (FIG / 'provenance.json').write_text(json.dumps({'matplotlib': matplotlib.__version__,
        'summary_sha256': hashlib.sha256((RUN / 'summary.json').read_bytes()).hexdigest(),
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, indent=2), encoding='utf-8')
    note = ['# Frozen-candidate finite construction stress test', '', 'Protocol date: 30 November 2026. Final report verification: 1 December 2026 (Asia/Calcutta).', '',
            'I saved the stress protocol before generation and verified the v2.4 source freeze before and after execution. I made no checker changes on this pass. No model inference occurred. The generator imports no subject parser/checker/scorer; it renders a declared finite construction set and uses Decimal labels. A separate Fraction calculation agrees with every stored numeric conversion. This checks arithmetic, not independent linguistic interpretation.', '',
            f"The 36 parameter contexts cross three sites, two references, three duration representations and two height representations. Sixteen families produce {provenance['raw_cases']} raw instructions. Deduplication removes {provenance['deduplication_removed']} exact duplicates, leaving {summary['input_cases']} unique instructions: {summary['labelled_input_cases']} construction-labelled cases and {summary['boundary_input_cases']} boundary cases with no forced task label. No exact prior development string is included. Construction/template overlap and common authorship remain; absence of exact strings does not make this an independent holdout.", '',
            'Deduplication particularly affects omitted-field and wrong-dimension forms whose text does not use every parameter. All context memberships and raw/unique family counts are preserved. The first parameter representative supplies mutation examples for a deduplicated input; mutations are finite examples, not an enumeration of every possible wrong answer.', '',
            '## Observed results', '',
            f"The unchanged recognizer covers and agrees with all {summary['labelled_input_cases']} construction-defined references, abstains on all {summary['boundary_input_cases']} declared boundaries, and records {summary['case_runtime_errors']} case runtime errors. This is finite construction consistency, not a proof for all grammar strings or arbitrary English.", '',
            '| Checker | Labelled candidates released | Incorrect released | Correct withheld / 390 |', '|---|---:|---:|---:|']
    for method, label in methods:
        m = summary['labelled_candidate_methods'][method]
        note.append(f"| {label} | {m['released_labelled']} | {m['incorrect_released_labelled']} | {m['correct_withheld']} |")
    note += ['', 'The 1,680 labelled candidate responses contain 390 construction-correct answers and 1,290 authored wrong mutations. The remaining 120 candidates belong to unlabelled boundaries. The frozen checker releases all 390 correct candidates and flags all 1,290 supplied wrong candidates. Its wrong-release count is zero on this set only. Abstain-all also has no wrong release but withholds every correct answer; its selective error is undefined because nothing is released.', '',
             'The original checker releases 330 labelled candidates: 258 correct and 72 wrong. Of its 72 wrong releases, 48 use the dropped-hundreds mutation and 24 ignore explicit non-creation. It also withholds 132 correct candidates: 96 flags and 36 unresolved cases. These counts describe these selected mutations, not errors produced by an LLM or their prevalence in natural language.', '',
             'Boundary outcomes remain separate: the frozen checker is unresolved for all 120. The original checker agrees on 48, flags 60 and is unresolved on 12. No semantic accuracy score is assigned to boundary candidates because a complete task-answer policy is intentionally not supplied.', '',
             '## Why the clean result is limited', '',
             'The generator was designed with knowledge of the declared grammar and earlier failures. Broad success on supported constructions is expected from a compatible implementation; increasing case count does not create independent evidence. The mutation operators also reflect known failure types. The test can reveal implementation inconsistencies and failure-mode regressions but cannot estimate deployment error probability, represent operator language or prove novelty.', '',
             'There are only 36 reused parameter contexts and sixteen construction families; candidates and strings are highly related. I report finite counts and no significance test or population confidence interval. No false-release guarantee follows from zero observed failures. Source spans and agreeing arithmetic implementations are not formal semantic proofs.', '',
             'The original nine unsupported development instructions are not made supported by this result. The raw local-model scores remain 13/36 and 35/36. Recognizer-only output already supplies meanings on the supported grammar, so an added LLM benefit remains unestablished.', '',
             '## Next evidence gate', '',
             'The next useful work is a detailed closest-method/artifact comparison and a clear claim-to-evidence map before more headline benchmarks. Any bug fixes prompted by this stress set need a new version and subsequent evaluation; this set then becomes development material. Formal-language construction labels can support a synthetic study without pretending independent human annotation exists. General natural-language claims require a different evidence design.', '',
             'Evidence: `00_admin/frozen_stress_protocol_v0_1.md`, generator, `04_data/frozen_stress_v0_1`, frozen-source configuration/snapshots, one complete trace per case, 1,800 compact candidate decisions, empty case-failure list, per-family CSV, figure data and hashes. `report_frozen_stress.py` recomputes saved candidate metrics and regenerates this report/graph without inference or subject changes.', '']
    (ROOT / '03_notes/part_17_frozen_construction_stress.md').write_text('\n'.join(note), encoding='utf-8')
    print(json.dumps({'verified_cases': len(cases), 'verified_candidate_rows': len(decisions),
                      'source_freeze_unchanged': True, 'metrics_recomputed': True}, indent=2))


if __name__ == '__main__':
    main()
