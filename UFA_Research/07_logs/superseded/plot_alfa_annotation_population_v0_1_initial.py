"""Visualise assigned-label cohort changes and fold-label-invariant checks."""
from pathlib import Path
from fractions import Fraction
import csv
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    out = ROOT / '05_figures/alfa_annotation_population_v0_1'
    assert not out.exists(); out.mkdir()
    source = ROOT / '06_experiments/results/alfa_population_annotation_v0_1/population_result.json'
    folds = ROOT / '06_experiments/results/alfa_population_annotation_v0_1/fold_policy_comparison.csv'
    population = json.loads(source.read_text(encoding='utf-8'))['policies']; all_rows, excluded = population
    unknown = all_rows['rows']-excluded['rows']; other_zero = excluded['zero_label_rows']; nonzero = all_rows['nonzero_label_rows']
    share = Fraction(unknown, all_rows['zero_label_rows'])
    fig, axes = plt.subplots(1, 2, figsize=(12, 5), gridspec_kw={'width_ratios': [1.35, 1]})
    axes[0].barh([0, 1], [other_zero, other_zero], color='#16776f', label='Other artifact-zero rows')
    axes[0].barh([0, 1], [unknown, 0], left=[other_zero, other_zero], color='#c16b25', label='Explicit-unknown rows assigned zero')
    axes[0].barh([0, 1], [nonzero, nonzero], left=[other_zero+unknown, other_zero], color='#71609e', label='Artifact-nonzero rows')
    for i, value in enumerate([all_rows['rows'], excluded['rows']]):
        axes[0].text(value+250, i, f'{value:,}', va='center', fontsize=10)
    axes[0].set_yticks([0, 1], ['Artifact output\n47 sequences', 'Unknown excluded\n46 sequences'])
    axes[0].invert_yaxis(); axes[0].set_xlim(0, 55000); axes[0].set_xlabel('Preprocessed grid rows — not independent observations')
    axes[0].set_title(f'{unknown:,} explicit-unknown rows = {float(share)*100:.2f}% of artifact-zero rows')
    axes[0].legend(loc='lower left', bbox_to_anchor=(0, -.40), frameon=False, fontsize=9)
    with folds.open(encoding='utf-8', newline='') as stream:
        comparisons = list(csv.DictReader(stream))
    cells = [[r['seed'], r['raw_fold_id_differences'], r['coassignment_pair_changes']] for r in comparisons]
    axes[1].axis('off')
    table = axes[1].table(cellText=cells, colLabels=['Seed', 'Changed\nfold IDs', 'Changed\nsequence pairs'], loc='center', cellLoc='center', colWidths=[.18, .35, .42])
    table.auto_set_font_size(False); table.set_fontsize(10); table.scale(1, 2)
    axes[1].set_title('Global renumbering; retained grouping unchanged')
    axes[1].text(.5, .08, '46 retained sequences; 1,035 pairs per seed\nFold mapping: 0→2, 1→0, 2→1', ha='center', transform=axes[1].transAxes, fontsize=10)
    fig.suptitle('Annotation-policy replay: population effect and a negative partition result', fontsize=14)
    fig.text(.5, .015, 'Zero is an artifact-assigned label, not verified health. Grid mass is not false-alarm exposure. No detector was trained or scored.', ha='center', fontsize=9)
    fig.tight_layout(rect=[0, .13, 1, .92])
    for suffix in ['png', 'svg']:
        fig.savefig(out / f'annotation_policy_and_folds.{suffix}', dpi=170)
    plt.close(fig)
    values = {'date': '2026-12-02', 'policies': population, 'explicit_unknown_rows': unknown,
              'unknown_share_of_artifact_zero_exact': str(share), 'unknown_sample_grid_mass_seconds_exact': str(Fraction(unknown, 10)),
              'sources': [{'path': str(p.relative_to(ROOT)), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in [source, folds]],
              'scope': 'Local preprocessing and split-function replay only; not true healthy exposure, model accuracy or historical paper result reproduction.'}
    (out / 'numeric_values_and_provenance.json').write_text(json.dumps(values, indent=2)+'\n', encoding='utf-8')
    print('Saved annotation-population figure, exact fractions and provenance.')

if __name__ == '__main__':
    main()
