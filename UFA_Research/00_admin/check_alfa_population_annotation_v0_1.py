"""Standard-library population/grid/label and partition-topology verification."""
from pathlib import Path, PurePosixPath
from collections import Counter, defaultdict
import ast
import csv
import gzip
import hashlib
import itertools
import json
import re
import zipfile
import zlib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '06_experiments/results/alfa_population_annotation_v0_1'
STEP = 100_000_000

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1_048_576):
            h.update(block)
    return h.hexdigest()

def read_csv(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))

def main():
    destination = ROOT / '07_logs/part_50_population_checks.json'
    assert not destination.exists(), 'Refusing verification replacement'
    acquisition = json.loads((ROOT / '04_data/alfa_population_annotation_v0_1/acquisition.json').read_text(encoding='utf-8'))
    assert acquisition['success'] and len(acquisition['members']) == 1590
    archive_info = acquisition['archive']; path = ROOT.parent / archive_info['local_path']
    h = hashlib.sha256(); md5 = hashlib.md5(); n = 0
    with path.open('rb') as stream:
        while block := stream.read(1_048_576):
            h.update(block); md5.update(block); n += len(block)
    assert n == archive_info['bytes'] == 271996798 and h.hexdigest() == archive_info['sha256'] and md5.hexdigest() == archive_info['md5'] == acquisition['file_metadata']['computed_md5']
    for member in acquisition['members']:
        content = (ROOT.parent / member['local_path']).read_bytes()
        assert len(content) == member['bytes'] and hashlib.sha256(content).hexdigest() == member['sha256'] and f'{zlib.crc32(content):08x}' == member['crc32']
    with zipfile.ZipFile(ROOT / '01_sources/artifact_metadata/S35_federated_code.zip') as z:
        source = z.read('src/prepare_data.py').decode('utf-8')
    constants = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in {'TOPICS', 'LEAKY_TOPICS'}:
            constants[node.targets[0].id] = ast.literal_eval(node.value)
    topics = {**constants['TOPICS'], **constants['LEAKY_TOPICS']}
    by_folder = defaultdict(dict)
    for member in acquisition['members']:
        pure = PurePosixPath(member['member']); by_folder[str(pure.parent)][pure.name] = member
    manifest = read_csv(OUT / 'population_manifest.csv'); assert len(manifest) == 47
    independent = {}; topic_bounds = []
    for entry in manifest:
        flight = entry['flight']; members = by_folder[entry['source_folder']]; bounds = []
        for topic, mapping in topics.items():
            member = members.get(f'{flight}-{topic}.csv')
            if member is None:
                continue
            with (ROOT.parent / member['local_path']).open(encoding='utf-8', newline='') as stream:
                reader = csv.DictReader(stream); fields = reader.fieldnames or []
                if '%time' not in fields or not any(col in fields for col in mapping):
                    continue
                times = []
                for row in reader:
                    assert re.fullmatch(r'0|[1-9][0-9]*', row['%time'])
                    times.append(int(row['%time']))
            if times:
                item = {'flight': flight, 'topic': topic, 'rows': len(times), 'minimum_timestamp_ns': min(times), 'maximum_timestamp_ns': max(times)}
                topic_bounds.append(item); bounds.append(item)
        assert bounds
        start = min(r['minimum_timestamp_ns'] for r in bounds); end = max(r['maximum_timestamp_ns'] for r in bounds)
        first = ((start+STEP-1)//STEP)*STEP; last = (end//STEP)*STEP; count = (last-first)//STEP+1
        annotation_starts = []
        for name, member in members.items():
            if '-failure_status-' not in name:
                continue
            with (ROOT.parent / member['local_path']).open(encoding='utf-8', newline='') as stream:
                first_row = next(csv.DictReader(stream), None)
            if first_row is not None:
                assert re.fullmatch(r'0|[1-9][0-9]*', first_row['%time'])
                annotation_starts.append(int(first_row['%time']))
        onset = min(annotation_starts) if annotation_starts else None
        zero = count if onset is None else min(count, max(0, (onset-first+STEP-1)//STEP))
        assert count == int(entry['rows']) and first == int(entry['first_grid_ns']) and last == int(entry['last_grid_ns'])
        assert zero == int(entry['zero_labels']) and count-zero == int(entry['nonzero_labels'])
        assert bool(entry['onset_s']) == bool(annotation_starts)
        independent[flight] = {'first': first, 'last': last, 'rows': count, 'onset': onset, 'zero': zero,
                               'unknown': entry['explicit_unknown'] == 'True', 'source': entry}
    seen = Counter(); labels = defaultdict(Counter)
    with gzip.open(OUT / 'all_grid_labels.csv.gz', 'rt', encoding='utf-8', newline='') as stream:
        for row in csv.DictReader(stream):
            flight = row['flight']; value = independent[flight]; stamp = int(row['timestamp_ns'])
            assert stamp == value['first'] + seen[flight]*STEP
            expected = 0 if value['onset'] is None or stamp < value['onset'] else 1
            assert int(row['artifact_label']) == expected and row['explicit_unknown'] == str(value['unknown'])
            seen[flight] += 1; labels[flight][expected] += 1
    assert all(seen[f] == r['rows'] and labels[f][0] == r['zero'] for f,r in independent.items())
    population = json.loads((OUT / 'population_result.json').read_text()); assert not population['failures'] and not population['warnings']
    for summary in population['policies']:
        retained = list(independent.values()) if summary['policy'] == 'artifact_all_usable' else [v for v in independent.values() if not v['unknown']]
        assert summary['sequences'] == len(retained) and summary['rows'] == sum(r['rows'] for r in retained)
        assert summary['zero_label_rows'] == sum(r['zero'] for r in retained) and summary['nonzero_label_rows'] == sum(r['rows']-r['zero'] for r in retained)
        assert summary['date_hour_keys'] == len({r['source']['client'] for r in retained})
        assert summary['raw_name_candidates'] == len({r['source']['raw_name_candidate'] for r in retained})
    primary = json.loads((ROOT / '06_experiments/results/alfa_annotation_replay_v0_1/result.json').read_text())
    for case in primary['cases']:
        value = independent[PurePosixPath(case['source_folder']).name]
        assert case['rows'] == value['rows'] and case['first_grid_timestamp_ns'] == value['first'] and case['last_grid_timestamp_ns'] == value['last']
    assignments = defaultdict(lambda: defaultdict(dict))
    for row in read_csv(OUT / 'flight_mode_fold_assignments.csv'):
        assignments[int(row['seed'])][row['policy']][row['flight']] = int(row['fold'])
    topology = []
    for row in read_csv(OUT / 'fold_policy_comparison.csv'):
        seed = int(row['seed']); old = assignments[seed]['artifact_all_usable']; new = assignments[seed]['exclude_explicit_unknown']
        common = set(old)&set(new); table = Counter((old[f], new[f]) for f in common)
        choose2 = lambda k: k*(k-1)//2
        a = Counter(old[f] for f in common); b = Counter(new[f] for f in common)
        changed = sum(choose2(n) for n in a.values())+sum(choose2(n) for n in b.values())-2*sum(choose2(n) for n in table.values())
        best = max(sum(table[(i,perm[i])] for i in range(3)) for perm in itertools.permutations(range(3)))
        assert len(common) == int(row['common_sequences']) and choose2(len(common)) == int(row['common_sequence_pairs'])
        assert changed == int(row['coassignment_pair_changes'])
        assert len(common)-sum(table[(i,i)] for i in range(3)) == int(row['raw_fold_id_differences'])
        assert len(common)-best == int(row['sequence_differences_after_best_permutation'])
        topology.append({'seed': seed, 'coassignment_changes': changed, 'best_permutation_mismatches': len(common)-best})
    assert {x['seed'] for x in topology} == set(range(5))
    config = json.loads((OUT / 'config_before_calls.json').read_text())
    assert config['driver_sha256'] == sha(ROOT / '06_experiments/alfa_population_annotation_v0_1.py')
    directory = ROOT / '04_data/population_annotation_independent_v0_1'; assert not directory.exists(); directory.mkdir()
    with (directory / 'mapped_topic_time_bounds.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(topic_bounds[0])); writer.writeheader(); writer.writerows(topic_bounds)
    report = {'date': '2026-12-02', 'complete_processed_zip_md5_sha_reverified': True,
              'source_csv_member_crc_sha_reverified': 1590, 'independently_checked_sequences': len(independent),
              'saved_grid_label_rows_checked': sum(seen.values()), 'integer_grids_and_assigned_label_boundaries_verified': True,
              'first_two_replay_cases_reproduced': True, 'partition_check_method': 'Independent contingency-table pair-count identity; fold-label permutation accounted for',
              'fold_topology': topology, 'standard_library_checker_no_author_function_execution': True,
              'scope': 'Input integrity, preprocessing grid/assigned labels and local split topology only; no field-value, ground-truth, prediction or paper-metric validation.'}
    destination.write_text(json.dumps(report, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(report, indent=2))

if __name__ == '__main__':
    main()
