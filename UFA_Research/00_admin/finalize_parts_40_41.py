"""Register scoped primary-source reviews and preserve the prior archive evidence."""
from pathlib import Path
import csv
import hashlib
import io
import json

ROOT = Path(__file__).resolve().parents[1]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

old = json.loads((ROOT / '07_logs/manifest.json').read_text(encoding='utf-8'))
changes = [row['path'] for row in old['files']
           if sha(ROOT / row['path']) != row['sha256']]
assert not changes, changes

screen = {
    'review_date': '2026-12-02',
    'scope': 'Primary abstract/version metadata and dataset documentation; no full-method or numeric-data review.',
    'sources': [
        {'id': 'P38', 'title': 'ALFA: A Dataset for UAV Fault and Anomaly Detection',
         'authors': ['Azarakhsh Keipour', 'Mohammadreza Mousaei', 'Sebastian Scherer'],
         'url': 'https://arxiv.org/abs/1907.06268v2', 'version': 'v2',
         'version_date': '2020-10-24', 'journal_year': 2021,
         'doi': '10.1177/0278364920966642',
         'reviewed': 'Abstract and bibliographic metadata only; dataset documentation separately reviewed.'},
        {'id': 'P39', 'title': 'TGTV: Interpretable Multivariate Time-Series Anomaly Detection in UAV Telemetry',
         'authors': ['Zixuan Wang', 'Changbo Shi', 'Ji Liu', 'Shiping Chen'],
         'url': 'https://arxiv.org/abs/2610.38106v2', 'version': 'v2',
         'version_date': '2026-11-18', 'reviewed': 'Abstract and version metadata only.',
         'version_note': 'Earlier indexed v1 has a different title and author list; v2 is the reviewed record.'},
        {'id': 'P40', 'title': 'AeroTSBoost: Temporal-Statistical Boosting for Real-World UAV Telemetry Anomaly Mining',
         'authors': ['Junhao Wei', 'Haochen Li', 'Yanxiao Li', 'Yifu Zhao', 'Dexing Yao', 'Baili Lu', 'Xudong Ye', 'Sio-Kei Im', 'Yapeng Wang', 'Xu Yang'],
         'url': 'https://arxiv.org/abs/2605.25639v2', 'version': 'v2',
         'version_date': '2026-05-26', 'reviewed': 'Abstract and version metadata only.'}
    ],
    'numeric_data_downloaded': False, 'new_model_fits': 0,
    'novelty_established': False, 'candidate_selected': False,
    'embedded_document_instructions': 'Source text treated as evidence, not user instructions.'
}
path = ROOT / '01_sources/artifact_metadata/part_41_primary_screen.json'
assert not path.exists()
path.write_text(json.dumps(screen, indent=2) + '\n', encoding='utf-8')

record = json.loads((ROOT / '01_sources/artifact_metadata/S27_alfa_record.json').read_text(encoding='utf-8'))
readme_meta = next(x for x in record['files'] if x['name'] == 'README.txt')
readme = ROOT / '01_sources/artifact_metadata/S27_alfa_README.txt'
assert readme.stat().st_size == readme_meta['size']
assert hashlib.md5(readme.read_bytes()).hexdigest() == readme_meta['computed_md5']

register = ROOT / '04_data/source_register.csv'
original = register.read_bytes()
rows = [
    ['P36-AIP', 'P36 article-in-press targeted review', 'publisher preliminary fulltext web view',
     'https://www.nature.com/articles/s41597-026-06716-3_reference.pdf', '2026-12-02',
     'Part 40: Data Acquisition; Data Records; Code Availability only; not final VOR or complete paper; local PDF acquisition and screenshots failed'],
    ['S26', 'ALFA creator dataset page', 'creator documentation snapshot',
     'https://theairlab.org/alfa-dataset/', '2026-12-02',
     'Part 41: dataset overview and sequence table; no numerical records or fault-creation procedures implemented'],
    ['S27', 'ALFA figshare record 12707963 v1 and README', 'creator registry metadata and README',
     'https://api.figshare.com/v2/articles/12707963', '2026-12-02',
     'Part 41: file sizes/licence metadata and full README; README size/MD5 verified; registry CC BY 4.0 conflicts with README CC0; numeric ZIPs not acquired'],
    ['S28', 'ALFA tools README', 'creator repository mutable master snapshot',
     'https://github.com/castacks/alfa-dataset-tools', '2026-12-02',
     'Part 41: tool overview/citations/licence; archived README SHA records snapshot; no tools installed or executed']
]
for s in screen['sources']:
    rows.append([s['id'], s['title'], 'version-pinned primary abstract screen', s['url'], '2026-12-02',
                 'Part 41: ' + s['reviewed'] + ' No implementation or reported result reproduced.'])
existing = {r[0] for r in csv.reader(io.StringIO(original.decode('utf-8-sig')))}
assert not existing.intersection(r[0] for r in rows)
buf = io.StringIO(newline=''); csv.writer(buf).writerows(rows)
assert original.endswith(b'\n')
register.write_bytes(original + buf.getvalue().encode('utf-8'))
assert register.read_bytes().startswith(original)

worklog = {
    'date': '2026-12-02',
    'parts': [40, 41],
    'automated_assistance': 'Codex assisted source retrieval, scoped review, documentation and archive integrity checks.',
    'completed': ['Part 40 targeted preliminary publisher-text review and bounded processing-file inventory',
                  'Part 41 labelled civil-UAV dataset documentation and close-prior-art abstract screen',
                  'Explicit pending gates before numeric acquisition or fitting'],
    'not_completed': ['Final published P36 review', 'Full methods review of P38-P40',
                      'ALFA numeric data audit', 'Novel contribution selection', 'Aircraft simulator'],
    'new_model_fits': 0, 'qwen_weights_changed': False,
    'retained_prior_artifacts_checked': len(old['files']),
    'prior_evidence_changes_before_registration': changes,
    'source_register_original_sha256': hashlib.sha256(original).hexdigest(),
    'source_register_original_bytes': len(original),
    'source_register_prefix_preserved': True,
    'alfa_readme': {'path': str(readme.relative_to(ROOT)), 'bytes': readme.stat().st_size,
                    'sha256': sha(readme), 'registry_md5_verified': True},
    'limits': 'Clock result remains supporting; exporter intent unresolved. ALFA and proposed question are candidates, not a discovery or fighter capability.'
}
(ROOT / '07_logs/parts_40_41_worklog.json').write_text(json.dumps(worklog, indent=2) + '\n', encoding='utf-8')
print('Registered 7 source/version records; preserved all', len(old['files']), 'prior artifacts before registration; README verified.')
