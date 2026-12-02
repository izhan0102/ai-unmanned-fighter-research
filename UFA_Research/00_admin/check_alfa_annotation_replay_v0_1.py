"""Independent standard-library source/time-grid/label check; no author execution."""
from pathlib import Path, PurePosixPath
from collections import Counter
from decimal import Decimal
import ast
import csv
import gzip
import hashlib
import json
import re
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '06_experiments/results/alfa_annotation_replay_v0_1'
STEP = 100_000_000

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    report_path = ROOT / '07_logs/part_49_replay_checks.json'
    assert not report_path.exists(), 'Refusing check-report replacement'
    acquisition = json.loads((ROOT / '04_data/alfa_annotation_replay_v0_1/acquisition.json').read_text(encoding='utf-8'))
    selection = json.loads((ROOT / '04_data/alfa_annotation_replay_v0_1/selection_before_acquisition.json').read_text(encoding='utf-8'))
    result = json.loads((OUT / 'result.json').read_text(encoding='utf-8'))
    config = json.loads((OUT / 'config_before_calls.json').read_text(encoding='utf-8'))
    assert config['packages'] == {'numpy': '2.2.6', 'pandas': '2.3.3'}
    assert config['driver_sha256'] == sha(ROOT / '06_experiments/alfa_annotation_replay_v0_1.py')
    assert config['protocol_sha256'] == sha(ROOT / '00_admin/alfa_annotation_replay_protocol_v0_1.md')
    for member in acquisition['members']:
        path = ROOT.parent / member['local_path']; content = path.read_bytes()
        assert len(content) == member['bytes'] and hashlib.sha256(content).hexdigest() == member['sha256']
        assert f'{zlib.crc32(content):08x}' == member['crc32']
    with zipfile.ZipFile(ROOT / '01_sources/artifact_metadata/S35_federated_code.zip') as archive:
        source = archive.read('src/prepare_data.py').decode('utf-8')
    constants = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in {'TOPICS', 'LEAKY_TOPICS'}:
            constants[node.targets[0].id] = ast.literal_eval(node.value)
    topics = {**constants['TOPICS'], **constants['LEAKY_TOPICS']}
    bounds = []; summaries = []
    for case in selection['selections']:
        role = case['role']; flight = PurePosixPath(case['folder']).name
        members = [m for m in acquisition['members'] if m['role'] == role]
        by_name = {PurePosixPath(m['member']).name: m for m in members}
        assert not any('-failure_status-' in name for name in by_name)
        selected_bounds = []
        for topic, mapping in topics.items():
            member = by_name.get(f'{flight}-{topic}.csv')
            if member is None:
                continue
            path = ROOT.parent / member['local_path']
            with path.open(encoding='utf-8', newline='') as stream:
                reader = csv.DictReader(stream); header = reader.fieldnames or []
                if '%time' not in header or not any(name in header for name in mapping):
                    continue
                times = []
                for row in reader:
                    text = row['%time']; assert re.fullmatch(r'0|[1-9][0-9]*', text), (path.name, text)
                    times.append(int(text))
            if not times:
                continue
            entry = {'role': role, 'topic': topic, 'rows': len(times), 'minimum_receive_timestamp_ns': min(times),
                     'maximum_receive_timestamp_ns': max(times), 'source_sha256': member['sha256']}
            bounds.append(entry); selected_bounds.append(entry)
        assert selected_bounds
        raw_start = min(r['minimum_receive_timestamp_ns'] for r in selected_bounds)
        raw_end = max(r['maximum_receive_timestamp_ns'] for r in selected_bounds)
        first = ((raw_start + STEP - 1) // STEP) * STEP
        last = (raw_end // STEP) * STEP
        expected_rows = (last-first) // STEP + 1
        expected = next(r for r in result['cases'] if r['role'] == role)
        assert expected['success'] and expected['usable'] and expected_rows >= 100
        assert expected['rows'] == expected_rows and expected['first_grid_timestamp_ns'] == first and expected['last_grid_timestamp_ns'] == last
        assert expected['label_histogram'] == {'0': expected_rows} and expected['onset_is_missing'] and expected['onset_s'] is None
        histogram = Counter(); seen = 0
        with gzip.open(OUT / f'{role}_grid_and_labels.csv.gz', 'rt', encoding='utf-8', newline='') as stream:
            for index, row in enumerate(csv.DictReader(stream)):
                timestamp = int(row['timestamp_ns']); assert timestamp == first + index * STEP
                assert abs(Decimal(row['returned_relative_seconds']) - Decimal(timestamp-raw_start)/Decimal(10**9)) <= Decimal('1e-9')
                histogram[int(row['artifact_label'])] += 1
                assert row['excluded_as_explicit_unknown'] == str(role == 'unknown')
                seen += 1
        assert seen == expected_rows and dict(histogram) == {0: expected_rows}
        assert expected['timestamp_span_ns'] == last-first
        assert expected['sample_grid_mass_seconds_numerator'] == seen and expected['sample_grid_mass_seconds_denominator'] == 10
        assert expected['explicit_unknown_quarantine_included_rows'] == (0 if role == 'unknown' else seen)
        summaries.append({'role': role, 'mapped_topics': len(selected_bounds), 'rows': seen,
                          'raw_topic_extent_start_ns': raw_start, 'raw_topic_extent_end_ns': raw_end,
                          'first_grid_ns': first, 'last_grid_ns': last, 'sample_grid_mass_seconds': str(Decimal(seen)/10),
                          'timestamp_span_seconds': str(Decimal(last-first)/10**9), 'zero_label_count': seen,
                          'unknown_quarantine_included_rows': 0 if role == 'unknown' else seen})
    directory = ROOT / '04_data/annotation_replay_independent_v0_1'; assert not directory.exists(); directory.mkdir()
    with (directory / 'mapped_topic_time_bounds.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(bounds[0])); writer.writeheader(); writer.writerows(bounds)
    report = {'date': '2026-12-02', 'source_csv_members_crc_sha_reverified': len(acquisition['members']),
              'standard_library_only_no_author_function_execution': True, 'independent_cases': summaries,
              'integer_grid_and_label_histograms_verified': True, 'relative_float_tolerance_seconds': '1e-9',
              'scope': 'Independent CSV/time-grid/label-count verification; not healthy-state certification, feature-value validation, full paper replay or detector metrics.'}
    report_path.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
