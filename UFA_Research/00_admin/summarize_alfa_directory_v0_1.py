"""Reproduce filename-only counts without inferring physical recording identity."""
from pathlib import Path, PurePosixPath
import collections
import csv
import json
import re

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_directory_audit_v0_1'

def summarize():
    with (OUT / 'processed_directory.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    counts = collections.Counter(str(PurePosixPath(r['path']).parent)
                                 for r in rows if r['path'].endswith('.csv'))
    inventory = []
    for folder, n in sorted(counts.items()):
        match = re.fullmatch(r'carbonZ_(\d{4}-\d{2}-\d{2}-\d{2}-\d{2}-\d{2})(?:_([1-9]\d*))?_(.+)', PurePosixPath(folder).name)
        assert match, folder
        inventory.append({'exact_folder': folder, 'csv_file_entries': n,
                          'filename_datetime': match[1], 'suffix_ordinal': match[2] or '',
                          'raw_source_match_verified': False, 'physical_flight_identity_verified': False})
    keys = collections.Counter(r['filename_datetime'] for r in inventory)
    summary = {'csv_containing_exact_folders': len(inventory),
               'distinct_filename_datetime_keys': len(keys),
               'keys_shared_by_multiple_folders': sum(n > 1 for n in keys.values()),
               'folders_per_key_distribution': {str(k): v for k, v in sorted(collections.Counter(keys.values()).items())},
               'csv_counts_per_folder_range': [min(counts.values()), max(counts.values())],
               'verified_raw_source_groups': 0, 'verified_independent_physical_flights': None,
               'interpretation': 'Datetime keys are filename metadata, not authenticated source identity or independent-flight counts.'}
    return inventory, summary

if __name__ == '__main__':
    inventory, summary = summarize()
    with (OUT / 'folder_inventory.csv').open(encoding='utf-8', newline='') as stream:
        saved = list(csv.DictReader(stream))
    normalized = [{k: str(v) for k, v in r.items()} for r in inventory]
    assert saved == normalized
    assert summary == json.loads((OUT / 'folder_summary.json').read_text(encoding='utf-8'))
    print('Saved folder inventory and all filename-only counts reproduced.')
