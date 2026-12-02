"""Check acquisition witnesses and exact path correspondences, without reading logs."""
from pathlib import Path, PurePosixPath
import collections
import csv
import hashlib
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_raw_link_audit_v0_1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_csv(path):
    with path.open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    assert all(None not in row for row in rows)
    return rows

def main():
    result = json.loads((OUT / 'result.json').read_text(encoding='utf-8'))
    assert result['success'] and result['numeric_members_read'] == 0
    assert result['requested_bytes'] <= result['cap_bytes']
    for path, expected in result['input_hashes'].items():
        assert sha(ROOT / path) == expected
    key = 'ALFA:' + result['source']['computed_md5']
    for request in result['requests']:
        assert request['success'] and not request['errors']
        cache_key = hashlib.sha256((key + f":{request['start']}:{request['end']}").encode()).hexdigest()
        path = ROOT.parent / '.local_runtime/alfa_directory_cache' / (cache_key + '.bin')
        assert path.stat().st_size == request['bytes'] and sha(path) == request['sha256']
    raw = read_csv(OUT / 'raw_directory.csv')
    links = read_csv(OUT / 'name_correspondence.csv')
    folders = read_csv(ROOT / '04_data/alfa_directory_audit_v0_1/folder_inventory.csv')
    assert len(raw) == 40 and len({r['path'] for r in raw}) == 40
    raw_bags = {r['path'] for r in raw if r['is_directory'] == 'False' and r['path'].endswith('.bag')}
    assert len(raw_bags) == 39
    assert len(links) == 47 and {r['processed_folder'] for r in links} == {r['exact_folder'] for r in folders}
    by_folder = {r['exact_folder']: r for r in folders}
    for row in links:
        assert row['status'] == 'unique_name_match' and row['candidate_count'] == '1'
        path = row['raw_candidate_path']
        assert path in raw_bags
        assert PurePosixPath(path).name == row['expected_raw_basename'] == 'carbonZ_' + by_folder[row['processed_folder']]['filename_datetime'] + '.bag'
        assert json.loads(row['all_candidates_json']) == [path]
        assert row['shared_content_verified'] == row['physical_flight_independence_verified'] == 'False'
    counts = collections.Counter(r['raw_candidate_path'] for r in links)
    assert len(counts) == 31 and collections.Counter(counts.values()) == {1: 19, 2: 8, 3: 4}
    assert len(raw_bags - set(counts)) == 8
    search = json.loads((ROOT / '07_logs/part_43_repository_search.json').read_text(encoding='utf-8'))
    for query in search['queries']:
        path = ROOT / query['path']
        assert query['acquired'] and path.stat().st_size == query['bytes'] and sha(path) == query['sha256']
        original = json.loads(path.read_bytes())
        assert original['total_count'] == query['total_count'] == 0
        assert original['items'] == [] and original['incomplete_results'] is False
    old = json.loads((ROOT / '07_logs/manifest.json').read_text(encoding='utf-8'))
    changes = [r['path'] for r in old['files'] if sha(ROOT / r['path']) != r['sha256']]
    assert set(changes) <= {'README.md', '04_data/source_register.csv', '04_data\\source_register.csv'}, changes
    work = json.loads((ROOT / '07_logs/part_43_worklog.json').read_text(encoding='utf-8'))
    register = (ROOT / '04_data/source_register.csv').read_bytes()
    assert hashlib.sha256(register[:work['source_register_original_bytes']]).hexdigest() == work['source_register_original_sha256']
    ids = [r[0] for r in csv.reader(register.decode('utf-8-sig').splitlines())]
    assert len(ids) == len(set(ids))
    checks = {'date': '2026-12-02', 'prior_manifest_artifacts_checked': len(old['files']),
              'prior_changed_paths': changes, 'all_other_prior_evidence_unchanged': True,
              'source_register_prefix_preserved': True, 'source_ids_unique': True,
              'raw_range_cache_witnesses_verified': len(result['requests']),
              'correspondence_rows_checked': len(links), 'unique_name_candidates': len(counts),
              'unmatched_raw_bag_paths': 8, 'shared_content_flags_remain_false': True,
              'original_repository_query_responses_verified': len(search['queries']),
              'numeric_members_read': 0, 'new_model_fits': 0,
              'scope': 'Integrity and name-correspondence checks only; no authenticated shared content, physical-flight count or leakage conclusion.'}
    path = ROOT / '07_logs/part_43_archive_checks.json'
    assert not path.exists(), 'Refusing check-report replacement'
    path.write_text(json.dumps(checks, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(checks, indent=2))

if __name__ == '__main__':
    main()
