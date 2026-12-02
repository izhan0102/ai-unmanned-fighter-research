"""Local population preprocessing/label and pure split-function replay; no models."""
from pathlib import Path, PurePosixPath
from collections import Counter
import ast
import csv
import gzip
import hashlib
import itertools
import json
import re
import sys
import traceback
import warnings
import zipfile
import alfa_annotation_replay_v0_1 as base
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '06_experiments/results/alfa_population_annotation_v0_1'
SEEDS = [0, 1, 2, 3, 4]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def write_csv(path, rows):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0])); writer.writeheader(); writer.writerows(rows)

def main():
    assert np.__version__ == '2.2.6' and pd.__version__ == '2.3.3'
    assert not OUT.exists(), 'Refusing population result replacement'
    acquisition_path = ROOT / '04_data/alfa_population_annotation_v0_1/acquisition.json'
    acquisition = json.loads(acquisition_path.read_text(encoding='utf-8')); assert acquisition['success']
    with (ROOT / '04_data/alfa_evidence_manifest_v0_1/manifest.csv').open(encoding='utf-8', newline='') as stream:
        evidence = sorted(list(csv.DictReader(stream)), key=lambda r: r['processed_folder'])
    assert len(evidence) == 47
    archive = ROOT / '01_sources/artifact_metadata/S35_federated_code.zip'
    with zipfile.ZipFile(archive) as z:
        prepare = z.read('src/prepare_data.py').decode('utf-8')
        federated = z.read('src/federated.py').decode('utf-8')
    functions, spans = base.load_reviewed_functions(prepare)
    pattern = None
    for node in ast.parse(prepare).body:
        if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'FLIGHT_RE' for t in node.targets):
            pattern = re.compile(ast.literal_eval(node.value.args[0]))
    assert pattern is not None
    split_node = next(n for n in ast.parse(federated).body if isinstance(n, ast.FunctionDef) and n.name == 'assign_folds')
    split_namespace = {'np': np, 'pd': pd}
    exec(compile(ast.Module(body=[split_node], type_ignores=[]), 'S35_reviewed_assign_folds', 'exec'), split_namespace)
    OUT.mkdir(parents=True)
    config = {'date': '2026-12-02', 'followup_after_known_two_case_results': True,
              'protocol_sha256': sha(ROOT / '00_admin/alfa_population_annotation_protocol_v0_1.md'),
              'acquisition_sha256': sha(acquisition_path), 'archive_sha256': sha(archive),
              'driver_sha256': sha(Path(__file__)), 'data_function_helper_sha256': sha(Path(base.__file__)),
              'prepare_function_spans': spans, 'split_function_span': {'start': split_node.lineno, 'end': split_node.end_lineno,
                  'source_sha256': hashlib.sha256(ast.get_source_segment(federated, split_node).encode('utf-8')).hexdigest()},
              'hz': 10, 'folds': 3, 'seeds': SEEDS, 'packages': {'numpy': np.__version__, 'pandas': pd.__version__},
              'python': sys.version, 'reviewed_author_functions_executed': ['read_topic', 'failure_onsets', 'build_flight', 'assign_folds'],
              'full_author_module_or_model_execution': False, 'new_model_fits': 0}
    (OUT / 'config_before_calls.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    rows = []; failures = []; warning_log = []
    data_root = ROOT.parent / '.local_runtime/alfa_population_annotation_v0_1/csv'
    with gzip.open(OUT / 'all_grid_labels.csv.gz', 'wt', encoding='utf-8', newline='') as sink:
        writer = csv.writer(sink); writer.writerow(['flight', 'timestamp_ns', 'relative_seconds', 'artifact_label', 'explicit_unknown'])
        for entry in evidence:
            folder = entry['processed_folder']; flight = PurePosixPath(folder).name
            try:
                with warnings.catch_warnings(record=True) as caught:
                    warnings.simplefilter('always')
                    frame = functions['build_flight'](str(data_root / Path(*PurePosixPath(folder).parts)), flight, 10)
                warning_log.extend({'flight': flight, 'category': w.category.__name__, 'message': str(w.message)} for w in caught)
                if frame is None:
                    failures.append({'flight': flight, 'outcome': 'returned_None'}); continue
                times = [int(t.value) for t in frame.index]; labels = [int(y) for y in frame['label']]
                match = pattern.match(flight); assert match
                unknown = entry['filename_annotation_category'] == 'unknown_explicit'
                onset = frame.attrs.get('onset_s'); onset = None if onset is None or not np.isfinite(onset) else float(onset)
                histogram = Counter(labels)
                row = {'flight': flight, 'source_folder': folder, 'date': match.group(1), 'hour': match.group(2),
                       'client': match.group(1)+'-'+match.group(2), 'condition': match.group(5), 'onset_s': onset,
                       'rows': len(frame), 'zero_labels': histogram[0], 'nonzero_labels': sum(n for y,n in histogram.items() if y != 0),
                       'first_grid_ns': times[0], 'last_grid_ns': times[-1], 'column_count': len(frame.columns),
                       'explicit_unknown': unknown, 'raw_name_candidate': entry['raw_candidate_path']}
                rows.append(row)
                for stamp, relative, label in zip(times, frame['t_rel'], labels, strict=True):
                    writer.writerow([flight, stamp, relative, label, unknown])
            except Exception as error:
                failures.append({'flight': flight, 'outcome': f'{type(error).__name__}: {error}', 'traceback': traceback.format_exc()})
    assert rows, 'No usable input; failures must be reviewed'
    write_csv(OUT / 'population_manifest.csv', rows)
    policies = []
    for policy in ['artifact_all_usable', 'exclude_explicit_unknown']:
        selected = rows if policy == 'artifact_all_usable' else [r for r in rows if not r['explicit_unknown']]
        policies.append({'policy': policy, 'sequences': len(selected), 'rows': sum(r['rows'] for r in selected),
                         'zero_label_rows': sum(r['zero_labels'] for r in selected), 'nonzero_label_rows': sum(r['nonzero_labels'] for r in selected),
                         'date_hour_keys': len({r['client'] for r in selected}), 'raw_name_candidates': len({r['raw_name_candidate'] for r in selected})})
    (OUT / 'population_result.json').write_text(json.dumps({'date': '2026-12-02', 'input_folders': 47,
        'usable_folders': len(rows), 'failures': failures, 'warnings': warning_log, 'policies': policies,
        'scope': 'Locally replayed preprocessing and assigned labels; no independent ground truth, predictions or published metric reproduction.'}, indent=2)+'\n', encoding='utf-8')
    assignments = []; comparisons = []
    manifests = {'artifact_all_usable': pd.DataFrame(rows).sort_values('flight').reset_index(drop=True),
                 'exclude_explicit_unknown': pd.DataFrame([r for r in rows if not r['explicit_unknown']]).sort_values('flight').reset_index(drop=True)}
    for seed in SEEDS:
        maps = {}
        for policy, manifest in manifests.items():
            folds = split_namespace['assign_folds'](manifest, 3, seed)
            maps[policy] = {str(flight): int(fold) for flight,fold in zip(manifest.flight, folds, strict=True)}
            assignments.extend({'seed': seed, 'policy': policy, 'flight': flight, 'fold': fold} for flight,fold in maps[policy].items())
        old, new = maps['artifact_all_usable'], maps['exclude_explicit_unknown']; common = sorted(set(old)&set(new))
        changed_pairs = sum((old[a]==old[b]) != (new[a]==new[b]) for a,b in itertools.combinations(common, 2))
        candidates = [(sum(permutation[old[f]] != new[f] for f in common), permutation) for permutation in itertools.permutations(range(3))]
        best_mismatches, best = min(candidates)
        comparisons.append({'seed': seed, 'common_sequences': len(common), 'common_sequence_pairs': len(common)*(len(common)-1)//2,
            'raw_fold_id_differences': sum(old[f]!=new[f] for f in common), 'coassignment_pair_changes': changed_pairs,
            'best_old_to_new_fold_permutation_json': json.dumps(best), 'sequence_differences_after_best_permutation': best_mismatches})
    write_csv(OUT / 'flight_mode_fold_assignments.csv', assignments)
    write_csv(OUT / 'fold_policy_comparison.csv', comparisons)
    print(json.dumps({'population': policies, 'failures': len(failures), 'warnings': len(warning_log), 'fold_comparison': comparisons}, indent=2))

if __name__ == '__main__':
    main()
