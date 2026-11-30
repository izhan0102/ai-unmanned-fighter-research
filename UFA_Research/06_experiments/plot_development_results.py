"""Plot measured development results only, with no population inference."""
import csv
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
LOCAL_DEPS = ROOT.parent / '.local_runtime' / 'plotdeps'
if LOCAL_DEPS.exists():
    sys.path.insert(0, str(LOCAL_DEPS))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RESULTS = ROOT / '06_experiments' / 'results'
PARSER = RESULTS / 'parser_development_v0_1'
MODEL = RESULTS / 'qwen06b_development_v0_1'
OUT = ROOT / '05_figures' / 'development_pilot_v0_1'


def main():
    parser = json.loads((PARSER / 'summary.json').read_text(encoding='utf-8'))
    model = json.loads((MODEL / 'summary.json').read_text(encoding='utf-8'))
    diagnostic = json.loads((MODEL / 'posthoc_fence_diagnostic.json').read_text(encoding='utf-8'))
    predictions = [json.loads(line) for line in (MODEL / 'predictions.jsonl').read_text(encoding='utf-8').splitlines()]
    total = parser['scheduled_examples']
    if total != model['scheduled_examples'] or len(predictions) != total:
        raise ValueError('Scheduled input counts do not match')
    OUT.mkdir(parents=True, exist_ok=True)
    metrics = [('Format valid', 'format_valid_count'), ('Status correct', 'status_correct_count'),
               ('Strict contract correct', 'semantic_correct_count')]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), gridspec_kw={'width_ratios': [1.1, 1]})
    colors = ['#234f70', '#bf6534', '#8b9f4b']
    for index, (label, summary) in enumerate([('Parser (developed on these cases)', parser),
                                             ('Qwen3-0.6B Q8, CPU (strict, one pass)', model),
                                             ('Same model text, outer fence removed (post-hoc)', diagnostic)]):
        positions = [i + (index - 1) * 0.25 for i in range(len(metrics))]
        bars = axes[0].bar(positions, [summary[key] for _, key in metrics], width=0.23,
                           label=label, color=colors[index])
        axes[0].bar_label(bars, padding=3, fontsize=9)
    axes[0].set_xticks(range(len(metrics)), [label for label, _ in metrics], fontsize=9)
    axes[0].set_ylim(0, total + 5)
    axes[0].set_ylabel(f'Examples (out of {total} scheduled)')
    axes[0].set_title('A. Development outcomes', loc='left', fontsize=11)
    axes[0].legend(loc='upper center', bbox_to_anchor=(0.5, -0.15), fontsize=8, frameon=False)
    x_values, y_values, timing_rows = [], [], []
    for row in predictions:
        case, variant = row['example_id'].split('-V')
        case_number = int(case.removeprefix('D'))
        x_values.append(case_number + (int(variant) - 2) * 0.13)
        y_values.append(row['elapsed_s'])
        timing_rows.append({'example_id': row['example_id'], 'local_http_response_s': row['elapsed_s'],
                            'error': row.get('error') or ''})
    axes[1].scatter(x_values, y_values, s=30, color=colors[1], alpha=0.85)
    axes[1].set_xticks(range(1, 13), [str(i) for i in range(1, 13)])
    axes[1].set_xlabel('Development source-case group (three variants each)')
    axes[1].set_ylabel('Local HTTP response time (s)')
    axes[1].set_title('B. Measured model response times', loc='left', fontsize=11)
    axes[1].set_ylim(bottom=0)
    for axis in axes:
        axis.spines[['top', 'right']].set_visible(False)
        axis.grid(axis='y', alpha=0.2)
        axis.set_axisbelow(True)
    fig.suptitle('Fictional survey-metadata pilot: development data only', fontsize=13)
    fig.text(0.5, 0.015,
             'Provisional reference labels; no independent annotation or held-out evaluation. '
             'No confidence intervals or aircraft-performance claims.', ha='center', fontsize=8)
    fig.tight_layout(rect=(0, 0.12, 1, 0.94))
    for suffix in ('png', 'svg'):
        fig.savefig(OUT / f'development_comparison.{suffix}', dpi=180, bbox_inches='tight')
    plt.close(fig)
    with (OUT / 'latency_data.csv').open('w', encoding='utf-8', newline='') as output:
        writer = csv.DictWriter(output, fieldnames=list(timing_rows[0]))
        writer.writeheader()
        writer.writerows(timing_rows)
    inputs = [PARSER / 'summary.json', MODEL / 'summary.json', MODEL / 'posthoc_fence_diagnostic.json',
              MODEL / 'predictions.jsonl', Path(__file__)]
    provenance = {'figure': 'development_comparison', 'matplotlib_version': matplotlib.__version__,
                  'data_type': 'Measured development outcomes and response times; not independent test data',
                  'sources_sha256': {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                     for path in inputs}}
    (OUT / 'provenance.json').write_text(json.dumps(provenance, indent=2), encoding='utf-8')
    print('Saved development figure, numeric plot data and provenance.')


if __name__ == '__main__':
    main()
