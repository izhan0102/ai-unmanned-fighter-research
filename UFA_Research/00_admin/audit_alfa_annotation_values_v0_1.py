"""Passive annotation-file consistency gate; no physical state interpretation."""
from pathlib import Path, PurePosixPath
from collections import Counter
import csv
import hashlib
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_annotation_value_gate_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def value(token):
    if token.lower() in {'true', 'false'}:
        return 1 if token.lower() == 'true' else 0
    if re.fullmatch(r'-?[0-9]+', token):
        return int(token)
    raise ValueError('Unsupported annotation-value token')

def main():
    assert not OUT.exists(); OUT.mkdir()
    acquisition_path = ROOT / '04_data/alfa_population_annotation_v0_1/acquisition.json'
    acquisition = json.loads(acquisition_path.read_text(encoding='utf-8'))
    files = [m for m in acquisition['members'] if '-failure_status-' in m['member']]
    rows = []; failures = []
    for member in files:
        try:
            path = ROOT.parent / member['local_path']; assert sha(path) == member['sha256']
            with path.open(encoding='utf-8', newline='') as stream:
                reader = csv.DictReader(stream); assert {'%time', 'field.data'} <= set(reader.fieldnames or [])
                data = list(reader)
            assert data
            times = []; values = []
            for row in data:
                assert re.fullmatch(r'0|[1-9][0-9]*', row['%time'])
                times.append(int(row['%time'])); values.append(value(row['field.data']))
            monotone = all(b >= a for a,b in zip(times, times[1:]))
            positive = sum(v > 0 for v in values); nonpositive = len(values)-positive
            passed = monotone and values[0] > 0 and nonpositive == 0
            rows.append({'member': member['member'], 'folder': str(PurePosixPath(member['member']).parent),
                         'source_sha256': member['sha256'], 'rows': len(data), 'first_timestamp_ns': times[0],
                         'last_timestamp_ns': times[-1], 'timestamps_nondecreasing': monotone,
                         'first_value_positive': values[0] > 0, 'positive_values': positive, 'nonpositive_values': nonpositive,
                         'value_token_counts_json': json.dumps(dict(Counter(r['field.data'] for r in data))), 'passed': passed})
            if not passed:
                failures.append({'member': member['member'], 'reason': 'Value/timestamp consistency criterion failed'})
        except Exception as error:
            failures.append({'member': member['member'], 'reason': f'{type(error).__name__}: {error}'})
    if rows:
        with (OUT / 'annotation_files.csv').open('w', encoding='utf-8', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)
    with (ROOT / '06_experiments/results/alfa_population_annotation_v0_1/population_manifest.csv').open(encoding='utf-8', newline='') as stream:
        manifest = list(csv.DictReader(stream))
    folders = []
    for entry in manifest:
        matching = [r for r in rows if r['folder'] == entry['source_folder']]
        folders.append({'flight': entry['flight'], 'folder': entry['source_folder'], 'explicit_unknown': entry['explicit_unknown'],
                        'annotation_files': len(matching), 'earliest_annotation_ns': min(int(r['first_timestamp_ns']) for r in matching) if matching else '',
                        'supplied_annotation_consistent': bool(matching) and all(r['passed'] for r in matching)})
    with (OUT / 'folder_annotation_bounds.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(folders[0])); writer.writeheader(); writer.writerows(folders)
    summary = {'date': '2026-12-02', 'protocol_sha256': sha(ROOT / '00_admin/alfa_label_consistency_gate_v0_1.md'),
               'source_acquisition_sha256': sha(acquisition_path), 'annotation_files': len(files),
               'annotation_bearing_folders': len({r['folder'] for r in rows}), 'annotation_rows': sum(r['rows'] for r in rows),
               'failures': failures, 'passed': not failures and len(rows) == len(files) and len({r['folder'] for r in rows}) == 36,
               'physical_ground_truth_independently_verified': False,
               'scope': 'Consistency of supplied generic fault annotation positivity/timestamps only; no actuator-state interpretation or model fitting.'}
    (OUT / 'result.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(summary, indent=2))

if __name__ == '__main__':
    main()
