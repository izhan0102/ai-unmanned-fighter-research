"""Full-path source/annotation evidence manifest; no label creation or model use."""
from pathlib import Path, PurePosixPath
from collections import Counter, defaultdict
import ast
import csv
import hashlib
import json
import zipfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_evidence_manifest_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rows(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))

def main():
    assert not OUT.exists(), 'Refusing manifest replacement'
    OUT.mkdir()
    links_path = ROOT / '04_data/alfa_raw_link_audit_v0_1/name_correspondence.csv'
    directory_path = ROOT / '04_data/alfa_directory_audit_v0_1/processed_directory.csv'
    folders_path = ROOT / '04_data/alfa_directory_audit_v0_1/folder_inventory.csv'
    protocol = ROOT / '00_admin/alfa_metadata_contract_protocol_v0_1.md'
    folders = {r['exact_folder']: r for r in rows(folders_path)}
    paths = [r['path'] for r in rows(directory_path)]
    inspected = {}
    for acquire, result in [
        ('04_data/alfa_content_case_v0_1/acquisition.json', '06_experiments/results/alfa_content_fingerprints_v0_1/result.json'),
        ('04_data/alfa_replication_case_v0_1/acquisition.json', '06_experiments/results/alfa_replication_fingerprints_v0_1/result.json')]:
        a = json.loads((ROOT / acquire).read_text(encoding='utf-8')); r = json.loads((ROOT / result).read_text(encoding='utf-8'))
        assert a['success']
        raw = next(m for m in a['members'] if m['archive'] == 'raw.zip')
        cut_members = [m for m in a['members'] if m['archive'] != 'raw.zip']
        for member, comparison in zip(cut_members, r['comparisons'], strict=True):
            folder = str(PurePosixPath(member['member']).parent)
            inspected[folder] = {'raw_sha256': raw['sha256'], 'processed_sha256': member['sha256'],
                                'result_path': result, 'matches': comparison['exact_raw_matches'],
                                'denominator': comparison['comparable_messages']}
    manifest = []
    for link in rows(links_path):
        folder = link['processed_folder']; name = PurePosixPath(folder).name; stamp = folders[folder]['filename_datetime']
        category = 'unknown_explicit' if name.endswith('_no_ground_truth') else 'normal_named' if name.endswith('_no_failure') else 'other_named'
        annotation_paths = [p for p in paths if str(PurePosixPath(p).parent) == folder and '-failure_status-' in p and p.endswith('.csv')]
        evidence = inspected.get(folder)
        manifest.append({'processed_folder': folder, 'raw_candidate_path': link['raw_candidate_path'],
            'filename_datetime': stamp, 'date_hour_session_key': stamp[:13],
            'source_group_evidence': 'content_supported_with_recorded_payload_differences' if evidence else 'name_only',
            'raw_member_sha256_if_inspected': evidence['raw_sha256'] if evidence else '',
            'processed_member_sha256_if_inspected': evidence['processed_sha256'] if evidence else '',
            'content_result_path': evidence['result_path'] if evidence else '',
            'exact_match_messages': evidence['matches'] if evidence else '',
            'comparable_messages': evidence['denominator'] if evidence else '',
            'filename_annotation_category': category, 'failure_status_csv_path_count': len(annotation_paths),
            'failure_status_csv_paths_json': json.dumps(annotation_paths),
            'label_values_and_semantics_verified': False, 'physical_flight_independence_verified': False})
    with (OUT / 'manifest.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(manifest[0])); writer.writeheader(); writer.writerows(manifest)
    by_raw = defaultdict(set)
    for row in manifest:
        by_raw[row['raw_candidate_path']].add(row['date_hour_session_key'])
    assert all(len(v) == 1 for v in by_raw.values())
    unknown = [r for r in manifest if r['filename_annotation_category'] == 'unknown_explicit']
    code = ROOT / '01_sources/artifact_metadata/S35_federated_code.zip'
    with zipfile.ZipFile(code) as z:
        prepare = z.read('src/prepare_data.py').decode('utf-8')
        federated = z.read('src/federated.py').decode('utf-8')
        run = z.read('src/run_experiments.py').decode('utf-8')
    # Parse as syntax only. Do not import or execute the author's module.
    trees = {name: ast.parse(text) for name, text in [('prepare_data', prepare), ('federated', federated), ('run_experiments', run)]}
    spans = []
    wanted = {'failure_onsets', 'build_flight', 'load_flights', 'assign_folds', 'assign_session_folds'}
    for name, tree in trees.items():
        for node in tree.body:
            if isinstance(node, ast.FunctionDef) and node.name in wanted:
                spans.append({'member': 'src/' + name + '.py', 'function': node.name,
                              'start_line': node.lineno, 'end_line': node.end_lineno})
    summary = {'date': '2026-12-02', 'input_hashes': {str(p.relative_to(ROOT)): sha(p) for p in [links_path, directory_path, folders_path, protocol, code]},
        'processed_folders': len(manifest), 'raw_name_candidates': len(by_raw),
        'content_supported_processed_folders': len(inspected),
        'content_supported_raw_members': len({v['raw_sha256'] for v in inspected.values()}),
        'name_only_processed_folders': len(manifest) - len(inspected),
        'date_hour_keys': len({r['date_hour_session_key'] for r in manifest}),
        'all_raw_name_candidates_within_one_date_hour_key': True,
        'filename_annotation_categories': dict(Counter(r['filename_annotation_category'] for r in manifest)),
        'unknown_named_folders': [{'path': r['processed_folder'], 'failure_status_csv_path_count': r['failure_status_csv_path_count']} for r in unknown],
        'author_code_reviewed_function_spans': spans, 'author_code_executed': False,
        'usable_three_way_source_heldout_study_ready': False,
        'limits': 'Filename categories and annotation-file presence are not verified labels. Session-key compatibility is not a replay of actual folds. Two inspected raw members do not establish physical-flight independence or novelty.'}
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: v for k, v in summary.items() if k not in {'input_hashes', 'author_code_reviewed_function_spans'}}, indent=2))

if __name__ == '__main__':
    main()
