"""Plot observed receive-time extents and exact-match counts; not flight dynamics."""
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
    source = ROOT / '06_experiments/results/alfa_content_fingerprints_v0_1/result.json'
    result = json.loads(source.read_text(encoding='utf-8'))
    out = ROOT / '05_figures/alfa_content_case_v0_2'
    assert not out.exists(), 'Refusing figure replacement'
    out.mkdir()
    records = result['recordings']; origin = records[0]['first_receive_timestamp_ns']
    numeric = []
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={'width_ratios': [1.4, 1]})
    colors = ['#718096', '#187a72', '#b65d25']
    for index, record in enumerate(records):
        start = Fraction(record['first_receive_timestamp_ns'] - origin, 10**9)
        end = Fraction(record['last_receive_timestamp_ns'] - origin, 10**9)
        axes[0].plot([float(start), float(end)], [index, index], linewidth=14, solid_capstyle='butt', color=colors[index])
        numeric.append({'role': record['role'], 'start_seconds_exact': str(start),
                        'end_seconds_exact': str(end), 'elapsed_seconds_exact': str(end-start),
                        'all_messages': record['message_count']})
    axes[0].set_yticks(range(3), ['Raw member', 'Processed cut 1', 'Processed cut 2'])
    axes[0].invert_yaxis(); axes[0].set_ylim(2.5, -.5)
    axes[0].set_xlabel('Receive time relative to raw first message (s)')
    axes[0].set_title('One recording, two processed cuts')
    axes[0].grid(axis='x', alpha=.2)
    comparisons = result['comparisons']
    for index, comparison in enumerate(comparisons):
        total = comparison['comparable_messages']; matched = comparison['exact_raw_matches']
        value = matched / total if total else 0
        axes[1].barh(index, value, color=colors[index+1])
        missing = comparison['missing_comparable_messages']
        axes[1].text(.02, index, f'{matched:,} / {total:,} exact matches\n{missing:,} nonmatches retained', va='center', color='white', fontsize=9)
    axes[1].set_xlim(0, 1.03); axes[1].set_yticks(range(2), ['Cut 1', 'Cut 2']); axes[1].invert_yaxis()
    axes[1].set_xlabel('Matched fraction of comparable messages')
    axes[1].set_title('Timestamp + opaque payload fingerprint')
    fig.suptitle('ALFA content-correspondence case — not a detection benchmark', fontsize=13)
    fig.text(.5, .015, 'Raw-absent topic/type identities are excluded from match fractions and reported separately. One source case only.', ha='center', fontsize=9)
    fig.tight_layout(rect=[0, .06, 1, .94])
    for suffix in ['png', 'svg']:
        fig.savefig(out / f'recording_correspondence.{suffix}', dpi=170)
    plt.close(fig)
    with (out / 'time_extents.csv').open('w', encoding='utf-8', newline='') as sink:
        writer = csv.DictWriter(sink, fieldnames=list(numeric[0])); writer.writeheader(); writer.writerows(numeric)
    provenance = {'source': str(source.relative_to(ROOT)), 'source_sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                  'time_arithmetic': 'Integer timestamp differences, exact Fraction seconds; float conversion for drawing only',
                  'comparisons': comparisons, 'scope': 'Receive-time extents and source-message containment; no aircraft motion, detector performance or independent-flight count.'}
    (out / 'provenance.json').write_text(json.dumps(provenance, indent=2) + '\n', encoding='utf-8')
    print('Saved timeline, exact numeric extents, match counts and figure provenance.')

if __name__ == '__main__':
    main()
