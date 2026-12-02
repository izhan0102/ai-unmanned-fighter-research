"""Execute only reviewed author data/label functions on two bounded local inputs."""
from pathlib import Path, PurePosixPath
from collections import Counter
import ast
import csv
import glob
import gzip
import hashlib
from importlib.metadata import version
import json
import os
import traceback
import warnings
import zipfile
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / '.local_runtime/annotation_replay_deps'))
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '06_experiments/results/alfa_annotation_replay_v0_1'
FUNCTIONS = {'read_topic', 'failure_onsets', 'build_flight'}
CONSTANTS = {'TOPICS', 'LEAKY_TOPICS', 'RESIDUALS'}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def load_reviewed_functions(code):
    tree = ast.parse(code); namespace = {'np': np, 'pd': pd, 'os': os, 'glob': glob}
    found_constants = set(); function_nodes = []; spans = []
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name) and node.targets[0].id in CONSTANTS:
            name = node.targets[0].id
            namespace[name] = ast.literal_eval(node.value); found_constants.add(name)
        elif isinstance(node, ast.FunctionDef) and node.name in FUNCTIONS:
            function_nodes.append(node)
            source = ast.get_source_segment(code, node)
            spans.append({'function': node.name, 'start_line': node.lineno, 'end_line': node.end_lineno,
                          'source_sha256': hashlib.sha256(source.encode('utf-8')).hexdigest()})
    assert found_constants == CONSTANTS and {n.name for n in function_nodes} == FUNCTIONS
    # Only previously reviewed data-reading functions, not the downloaded module/main.
    exec(compile(ast.Module(body=function_nodes, type_ignores=[]), 'S35_reviewed_prepare_functions', 'exec'), namespace)
    return namespace, spans

def main():
    assert np.__version__ == '2.2.6' and pd.__version__ == '2.3.3', 'Use the exact author-pinned data dependencies'
    assert not OUT.exists(), 'Refusing first replay replacement'
    acquisition_path = ROOT / '04_data/alfa_annotation_replay_v0_1/acquisition.json'
    selection_path = ROOT / '04_data/alfa_annotation_replay_v0_1/selection_before_acquisition.json'
    acquisition = json.loads(acquisition_path.read_text(encoding='utf-8'))
    selection = json.loads(selection_path.read_text(encoding='utf-8'))
    assert acquisition['success'] and acquisition['selection_sha256'] == sha(selection_path)
    for member in acquisition['members']:
        path = ROOT.parent / member['local_path']; assert path.stat().st_size == member['bytes'] and sha(path) == member['sha256']
    archive = ROOT / '01_sources/artifact_metadata/S35_federated_code.zip'
    with zipfile.ZipFile(archive) as z:
        code = z.read('src/prepare_data.py').decode('utf-8')
    namespace, spans = load_reviewed_functions(code)
    OUT.mkdir(parents=True)
    config = {'date': '2026-12-02', 'protocol_sha256': sha(ROOT / '00_admin/alfa_annotation_replay_protocol_v0_1.md'),
              'acquisition_sha256': sha(acquisition_path), 'code_archive_sha256': sha(archive),
              'code_member': 'src/prepare_data.py', 'code_member_sha256': hashlib.sha256(code.encode('utf-8')).hexdigest(),
              'executed_function_spans': spans, 'driver_sha256': sha(Path(__file__)), 'hz': 10,
              'packages': {n: version(n) for n in ['numpy', 'pandas']}, 'python': sys.version,
              'python_executable': sys.executable,
              'full_author_module_or_main_executed': False, 'reviewed_author_preprocessing_functions_executed': True,
              'new_model_fits': 0, 'source_payload_values_saved': False}
    (OUT / 'config_before_calls.json').write_text(json.dumps(config, indent=2) + '\n', encoding='utf-8')
    result = {'date': '2026-12-02', 'cases': [], 'new_model_fits': 0,
              'scope': 'Local preprocessing/label-assignment replay only. Not published manifest/metric reproduction or validated healthy/fault labels.'}
    for case in selection['selections']:
        role = case['role']; flight = PurePosixPath(case['folder']).name
        members = [m for m in acquisition['members'] if m['role'] == role]
        folder = (ROOT.parent / members[0]['local_path']).parent
        item = {'role': role, 'source_folder': case['folder'], 'csv_members': len(members)}
        try:
            with warnings.catch_warnings(record=True) as caught:
                warnings.simplefilter('always')
                frame = namespace['build_flight'](str(folder), flight, 10)
            item['warnings'] = [{'category': w.category.__name__, 'message': str(w.message)} for w in caught]
            if frame is None:
                item.update(usable=False, outcome='returned_None')
            else:
                timestamps = [int(stamp.value) for stamp in frame.index]
                labels = [int(value) for value in frame['label']]
                assert timestamps and all(b-a == 100_000_000 for a, b in zip(timestamps, timestamps[1:]))
                included = role != 'unknown'
                with gzip.open(OUT / f'{role}_grid_and_labels.csv.gz', 'wt', encoding='utf-8', newline='') as stream:
                    writer = csv.writer(stream)
                    writer.writerow(['timestamp_ns', 'returned_relative_seconds', 'artifact_label', 'excluded_as_explicit_unknown'])
                    for stamp, relative, label in zip(timestamps, frame['t_rel'], labels, strict=True):
                        writer.writerow([stamp, relative, label, not included])
                onset = frame.attrs.get('onset_s')
                item.update(usable=True, outcome='returned_frame', rows=len(frame), columns=list(frame.columns),
                    first_grid_timestamp_ns=timestamps[0], last_grid_timestamp_ns=timestamps[-1], step_ns=100_000_000,
                    label_histogram=dict(sorted(Counter(labels).items())), onset_s=None if onset is None or not np.isfinite(onset) else float(onset),
                    onset_is_missing=onset is None or not np.isfinite(onset), surfaces=frame.attrs.get('surfaces'),
                    sample_grid_mass_seconds_numerator=len(frame), sample_grid_mass_seconds_denominator=10,
                    timestamp_span_ns=timestamps[-1]-timestamps[0], explicit_unknown_quarantine_included_rows=len(frame) if included else 0,
                    independent_ground_truth_validation=False)
            item['success'] = True
        except Exception as error:
            item.update(success=False, error=f'{type(error).__name__}: {error}', traceback=traceback.format_exc())
        result['cases'].append(item)
    (OUT / 'result.json').write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'cases': [{k: v for k, v in c.items() if k != 'columns'} for c in result['cases']]}, indent=2))

if __name__ == '__main__':
    main()
