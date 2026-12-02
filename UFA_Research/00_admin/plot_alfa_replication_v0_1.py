"""Two-case provenance figure with exact saved numeric values; no detector score."""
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
    out = ROOT / '05_figures/alfa_replication_v0_1'
    assert not out.exists(); out.mkdir()
    inputs = [ROOT / '06_experiments/results/alfa_content_fingerprints_v0_1/result.json',
              ROOT / '06_experiments/results/alfa_replication_fingerprints_v0_1/result.json']
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.5), gridspec_kw={'width_ratios': [1.2, 1]})
    numeric = []; colors = ['#177a73', '#b75a25']; sources = []
    for index, path in enumerate(inputs):
        result = json.loads(path.read_text()); records = result['recordings']; origin = records[0]['first_receive_timestamp_ns']
        sources.append({'path': str(path.relative_to(ROOT)), 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
        for n, record in enumerate(records):
            start = Fraction(record['first_receive_timestamp_ns'] - origin, 10**9)
            end = Fraction(record['last_receive_timestamp_ns'] - origin, 10**9)
            axes[index, 0].plot([float(start), float(end)], [n, n], lw=12, solid_capstyle='butt', color='#7a8798' if n == 0 else colors[index])
            numeric.append({'case': index+1, 'role': record['role'], 'start_seconds_exact': str(start),
                            'end_seconds_exact': str(end), 'messages': record['message_count']})
        ax = axes[index, 0]; ax.set_yticks(range(3), ['Raw', 'Cut 1', 'Cut 2']); ax.set_ylim(2.5, -.5)
        ax.set_title(f'Case {index+1}: receive-time extents'); ax.grid(axis='x', alpha=.2)
        ax.set_xlabel('Seconds relative to this raw member’s first message')
        for n, comparison in enumerate(result['comparisons']):
            matched = comparison['exact_raw_matches']; total = comparison['comparable_messages']; missing = comparison['missing_comparable_messages']
            axes[index, 1].barh(n, matched/total, color=colors[index])
            axes[index, 1].text(.02, n, f'{matched:,} / {total:,} exact matches\n{missing} nonmatches retained', color='white', va='center', fontsize=10)
        ax = axes[index, 1]; ax.set_xlim(0, 1.03); ax.set_yticks(range(2), ['Cut 1', 'Cut 2']); ax.invert_yaxis()
        ax.set_title(f'Case {index+1}: opaque message containment'); ax.set_xlabel('Matched fraction — not detection accuracy')
    fig.suptitle('Two selected ALFA source cases: replication of message correspondence', fontsize=14)
    fig.text(.5, .015, 'Both sibling pairs have zero exact-message intersection. All 400 nonmatches are retained. No physical-flight independence claimed.', ha='center', fontsize=10)
    fig.tight_layout(rect=[0, .05, 1, .94])
    for suffix in ['png', 'svg']:
        fig.savefig(out / f'two_source_cases.{suffix}', dpi=170)
    plt.close(fig)
    with (out / 'exact_time_extents.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(numeric[0])); writer.writeheader(); writer.writerows(numeric)
    (out / 'provenance.json').write_text(json.dumps({'date': '2026-12-02', 'sources': sources,
        'arithmetic': 'Integer differences and exact Fraction seconds; float conversion only for drawing',
        'scope': 'Two convenience cases; not a fault-detector benchmark or independent-flight sample.'}, indent=2)+'\n', encoding='utf-8')
    print('Saved two-case figure, exact timing values and source hashes.')

if __name__ == '__main__':
    main()
