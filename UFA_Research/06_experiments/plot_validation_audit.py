"""Plot saved development replay decisions without implying independent validation."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    source = ROOT / '06_experiments/results/metadata_validation_development_v0_1/summary.json'
    summary = json.loads(source.read_text(encoding='utf-8'))
    output = ROOT / '05_figures/metadata_validation_development_v0_1'
    output.mkdir(parents=True, exist_ok=True)
    keys = ['baseline_agreement', 'baseline_disagreement', 'output_contract_failure']
    values = [summary['checks'].get(key, 0) for key in keys]
    assert sum(values) == summary['scheduled_cases'] == 36
    fig, ax = plt.subplots(figsize=(9, 4.8))
    bars = ax.barh(['Agrees with development parser', 'Valid structure; parser disagreement',
                   'Output contract failure'], values, color=['#234f70', '#bf6534', '#8b9f4b'])
    ax.bar_label(bars, padding=4)
    ax.set_xlim(0, 19)
    ax.invert_yaxis()
    ax.set_xlabel('Saved responses out of 36 scheduled cases')
    ax.set_title('Metadata validator replay: visible development cases')
    fig.text(.5, .03, 'Shared parser/reference development; agreement is not independent truth or aircraft validation.',
             ha='center', fontsize=9)
    fig.subplots_adjust(left=.37, bottom=.2, right=.96, top=.87)
    fig.savefig(output / 'validation_replay.png', dpi=180)
    fig.savefig(output / 'validation_replay.svg')
    plt.close(fig)
    (output / 'plot_data.json').write_text(json.dumps(dict(zip(keys, values)), indent=2), encoding='utf-8')
    (output / 'provenance.json').write_text(json.dumps({'matplotlib': matplotlib.__version__,
        'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
        'script_sha256': hashlib.sha256(Path(__file__).read_bytes()).hexdigest()}, indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
