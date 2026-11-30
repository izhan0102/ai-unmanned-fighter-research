"""Generate a development diagnostic table/graph from saved probe replay."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / '06_experiments/results/validator_probes_v0_1'
FIG = ROOT / '05_figures/validator_probes_v0_1'


def main():
    audit_path = RESULTS / 'case_audit.json'
    audit = json.loads(audit_path.read_text(encoding='utf-8'))
    summary = json.loads((RESULTS / 'summary.json').read_text())
    config = json.loads((RESULTS / 'config_before_run.json').read_text())
    hashes = {path: hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == value
              for path, value in config['source_sha256'].items()}
    assert all(hashes.values())
    groups = [('Candidate matches provisional reference', [row for row in audit if row['reference_correct'] is True]),
              ('Candidate differs from provisional reference', [row for row in audit if row['reference_correct'] is False]),
              ('Boundary candidate, no assigned truth label', [row for row in audit if row['reference_correct'] is None])]
    decisions = ['agrees_with_baseline', 'flag', 'unresolved']
    table = [{'group': label, **{key: sum(row['validator']['decision'] == key for row in members) for key in decisions}}
             for label, members in groups]
    assert sum(sum(row[key] for key in decisions) for row in table) == summary['candidate_responses']
    assert table[0]['flag'] == summary['false_flags'] and table[1]['agrees_with_baseline'] == summary['false_agreements']
    assert dict(Counter(row['validator']['decision'] for row in audit)) == summary['all_decisions']
    FIG.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(11, 5))
    left = [0] * len(table)
    labels = ['Matches provisional reference\n(13 authored candidates)',
              'Differs from provisional reference\n(10 authored candidates)',
              'Contract/representation boundary\n(6 candidates; no truth label)']
    for key, label, color in zip(decisions, ['Agrees with parser', 'Flags response', 'Unresolved coverage'],
                                 ['#234f70', '#bf6534', '#8b9f4b']):
        values = [row[key] for row in table]
        bars = ax.barh(range(3), values, left=left, label=label, color=color)
        ax.bar_label(bars, labels=[str(value) if value else '' for value in values], label_type='center', color='white')
        left = [a + b for a, b in zip(left, values)]
    ax.set_yticks(range(3), labels)
    ax.invert_yaxis()
    ax.set_xlim(0, 14)
    ax.set_xlabel('Authored candidate responses; multiple candidates can share one instruction')
    ax.set_title('Original validator: targeted white-box development probes')
    ax.legend(loc='upper center', bbox_to_anchor=(.5, -.18), ncol=3, frameon=False)
    fig.text(.5, .025, '29 candidates / 20 constructed cases; provisional labels; not model error rates or unseen evaluation.', ha='center', fontsize=9)
    fig.subplots_adjust(left=.33, right=.97, bottom=.26, top=.87)
    fig.savefig(FIG / 'validator_probe_outcomes.png', dpi=180)
    fig.savefig(FIG / 'validator_probe_outcomes.svg')
    plt.close(fig)
    (FIG / 'plot_data.json').write_text(json.dumps(table, indent=2), encoding='utf-8')
    (FIG / 'provenance.json').write_text(json.dumps({'matplotlib': matplotlib.__version__,
        'audit_sha256': hashlib.sha256(audit_path.read_bytes()).hexdigest(),
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, indent=2), encoding='utf-8')
    (ROOT / '07_logs/part_11_evidence_checks.json').write_text(json.dumps({
        'recorded_source_hashes_match': hashes, 'saved_counts_recomputed': True,
        'candidate_rows': len(audit), 'new_model_inference': False}, indent=2), encoding='utf-8')
    lines = ['# Targeted probes reveal validator blind spots', '', 'Date: 30 November 2026.', '',
             'I tested the unchanged development validator using 20 deliberately constructed source cases and 29 authored candidate responses. I inspected the parser source before designing these cases. This is a white-box development diagnostic, not independent validation, a random sample or a new model run. I saved candidate outputs and intended meanings before running the diagnostic.', '',
             'Fourteen cases have provisional interpretations under the existing contract. Six cases expose representation or response-policy boundaries and have no forced expected JSON. There are 23 labelled candidates and six boundary candidates. Multiple candidates share instructions and must not be treated as independent scenarios.', '',
             '| Candidate category | Agrees with parser | Flagged | Unresolved |', '|---|---:|---:|---:|']
    for row in table:
        lines.append(f"| {row['group']} | {row['agrees_with_baseline']} | {row['flag']} | {row['unresolved']} |")
    lines += ['', 'Under the provisional interpretations, eight incorrect candidates receive agreement and eight correct candidates are flagged. These paired outcomes occur on eight source instructions. No percentages or population failure estimates follow from this targeted construction. The six boundary cases are excluded from reference-correctness totals.', '',
              '## What I inspected', '',
              '- P004–P006: typographic apostrophe, `Never create`, and a phrase separating `Do not` from `create` escape the narrow negation expression. A positive record candidate then agrees with the parser while the proposed non-creation response is flagged.',
              '- P007–P009: `one hundred twenty seconds` is reduced to 20 seconds; `two hundred seconds` is misclassified as having a missing unit; `one hundred twenty feet` is reduced to 20 feet. The exact intended conversions are 120 seconds, 200 seconds and 120 × 0.3048 = 36.576 metres. The last truncated interpretation gives 20 × 0.3048 = 6.096 metres.',
              '- P010: a prohibited PDF export triggers an unconditional PDF keyword rule even though the requested active operation is record preparation.',
              '- P012: `BRAVO, not ALPHA` is treated as a two-site conflict rather than an explicit selection and exclusion.',
              '- P011: an explicitly excluded MSL reference and selected AGL reference produce unresolved coverage. That is not successful interpretation, but it also is not false agreement.', '',
              '## Boundaries I did not relabel as adjudicated errors', '',
              'Leading-dot `.5 minutes` agrees with a candidate of 300 seconds after suffix extraction; negative duration and height literals agree with positive sign-stripped candidates. The unsupported `one hour` expression agrees with a missing-unit clarification even though a unit is present. These show missing coverage or policy checks, but the current contract does not supply complete response rules for all such inputs. I retain them as unlabelled boundary diagnostics. Scientific notation and conflicting heights remain unresolved in this run; I do not claim they were silently accepted.', '',
              'The contract permits spelled-out numbers generally, while the implementation supports only a small subset. The contract also lacks reason codes for several generic missing/conflicting fields and a clear policy for non-positive values. Expanding code without fixing the specification would hide those defects.', '',
              '## Consequence for the method', '',
              'The earlier validator replay flagged all known errors on the original development fixtures because it reused a parser fitted to those fixtures. These new probes demonstrate both shared wrong agreement and rejection of provisionally correct answers. The label `agrees_with_baseline` is therefore literal parser agreement, never permission or proof of correctness. Passing the earlier software checks did not establish language coverage.', '',
              'I preserved the original parser, validator and scorer bytes in the result source snapshot and changed none of their live files. A future fix must use a new version with declared input coverage, abstention outside that coverage, token/number handling that does not silently consume only a suffix, and an explicit specification for missing/conflicting information. Broad natural-language claims would still require separate evidence.', '',
              'These probes now become additional development material. I will not tune on them and later call them an unseen test. No human annotation, LLM response, flight simulation or aircraft capability is implied by this diagnostic.', '',
              '## Evidence and reproduction', '',
              'Cases: `04_data/validator_probes_v0_1`; frozen protocol: `00_admin/validator_probe_protocol_v0_1.md`; replay and source snapshots: `06_experiments/results/validator_probes_v0_1`; graph: `05_figures/validator_probes_v0_1`. The runner refuses overwrite. `report_validator_probes.py` verifies source hashes and regenerates the report/graph from saved outputs without rerunning a model.', '']
    (ROOT / '03_notes/part_11_validator_blind_spots.md').write_text('\n'.join(lines), encoding='utf-8')
    print(json.dumps(table, indent=2))


if __name__ == '__main__':
    main()
