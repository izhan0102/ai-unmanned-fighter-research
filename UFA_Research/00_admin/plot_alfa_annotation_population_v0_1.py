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
    out = ROOT / '05_figures/alfa_annotation_population_v0_2'
    assert not out.exists(); out.mkdir()
    source = ROOT / '06_experiments/results/alfa_population_annotation_v0_1/population_result.json'
    folds = ROOT / '06_experiments/results/alfa_population_annotation_v0_1/fold_policy_comparison.csv'
    population = json.loads(source.read_text(encoding='utf-8'))['policies']; all_rows, excluded = population
    unknown = all_rows['rows']-excluded['rows']; other_zero = excluded['zero_label_rows']; nonzero = all_rows['nonzero_label_rows']
    share = Fraction(unknown, all_rows['zero_label_rows'])
    fig = plt.figure(figsize=(13, 5.6))
    axes = [fig.add_axes([.15, .40, .49, .34]), fig.add_axes([.70, .35, .28, .43])]
    axes[0].barh([0, 1], [other_zero, other_zero], color='#16776f', label='Zero-labelled: other sequences')
    axes[0].barh([0, 1], [unknown, 0], left=[other_zero, other_zero], color='#c16b25', label='Zero-labelled: explicit unknown')
    axes[0].barh([0, 1], [nonzero, nonzero], left=[other_zero+unknown, other_zero], color='#71609e', label='Nonzero-labelled')
    for i, value in enumerate([all_rows['rows'], excluded['rows']]):
        axes[0].text(value+250, i, f'{value:,}', va='center', fontsize=10)
    axes[0].set_yticks([0, 1], ['Artifact output\n47 sequences', 'Unknown excluded\n46 sequences'])
    axes[0].invert_yaxis(); axes[0].set_xlim(0, 55000); axes[0].set_xlabel('Preprocessed grid rows — not independent observations')
    axes[0].set_title(f'Unknown contributes {unknown:,} zero-labelled rows\n{float(share)*100:.2f}% of that assigned-label class', fontsize=11)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='lower left', bbox_to_anchor=(.15, .13), frameon=False, fontsize=10)
    with folds.open(encoding='utf-8', newline='') as stream:
        comparisons = list(csv.DictReader(stream))
    cells = [[r['seed'], r['raw_fold_id_differences'], r['coassignment_pair_changes']] for r in comparisons]
    axes[1].axis('off')
    table = axes[1].table(cellText=cells, colLabels=['Seed', 'ID changes', 'Pair changes'], cellLoc='center', colWidths=[.18, .36, .46], bbox=[0, .23, 1, .63])
    table.auto_set_font_size(False); table.set_fontsize(10)
    axes[1].set_title('Fold IDs rotate; retained grouping is unchanged', fontsize=11)
    axes[1].text(.5, .02, '46 retained sequences; 1,035 pairs per seed\nFold mapping: 0→2, 1→0, 2→1', ha='center', transform=axes[1].transAxes, fontsize=10)
    fig.suptitle('Annotation-policy replay: population effect and a negative partition result', fontsize=14)
    fig.text(.5, .015, 'Zero is an artifact-assigned label, not verified health. Grid mass is not false-alarm exposure. No detector was trained or scored.', ha='center', fontsize=9)
    for suffix in ['png', 'svg']:
        fig.savefig(out / f'annotation_policy_and_folds.{suffix}', dpi=170)
    plt.close(fig)
    values = {'date': '2026-12-02', 'policies': population, 'explicit_unknown_rows': unknown,
              'unknown_share_of_artifact_zero_exact': str(share), 'unknown_sample_grid_mass_seconds_exact': str(Fraction(unknown, 10)),
              'sources': [{'path': str(p.relative_to(ROOT)), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()} for p in [source, folds]],
              'plot_script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              'layout_revision': 'v0_2 fixes overlapping legend/table text; all source values unchanged',
              'scope': 'Local preprocessing and split-function replay only; not true healthy exposure, model accuracy or historical paper result reproduction.'}
    (out / 'numeric_values_and_provenance.json').write_text(json.dumps(values, indent=2)+'\n', encoding='utf-8')
    print('Saved annotation-population figure, exact fractions and provenance.')

if __name__ == '__main__':
    main()
