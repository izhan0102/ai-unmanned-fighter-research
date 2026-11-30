from pathlib import Path
import sys,json,hashlib,csv,subprocess
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'06_experiments'))
from run_frozen_stress import metrics
checks={}
freeze=json.loads((ROOT/'00_admin/frozen_candidate_v2_4.json').read_text(encoding='utf-8'))
checks['frozen_sources_unchanged']={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in freeze['source_sha256'].items()}
assert all(checks['frozen_sources_unchanged'].values())
pool=ROOT/'06_experiments/results/frozen_stress_v0_1'
rows=[json.loads(line) for line in (pool/'candidate_decisions.jsonl').read_text(encoding='utf-8').splitlines()]
saved=json.loads((pool/'summary.json').read_text(encoding='utf-8'))
checks['stress_metrics_match']={name:metrics([r for r in rows if r['reference_correct'] is not None],name)==value for name,value in saved['labelled_candidate_methods'].items()}
assert all(checks['stress_metrics_match'].values())
ledger=list(csv.DictReader((ROOT/'04_data/current_claim_evidence_ledger.csv').open(encoding='utf-8')))
checks['claim_ledger_evidence_exists']={r['claim_id']:(ROOT/r['evidence_path_relative_to_research']).exists() for r in ledger}
assert all(checks['claim_ledger_evidence_exists'].values())
acq=json.loads((ROOT/'07_logs/part_18_source_acquisition.json').read_text(encoding='utf-8'))
checks['source_acquisition_log_present']=bool(acq)
checks['archived_pdf_hashes_match']={r['id']:hashlib.sha256((ROOT/f"01_sources/papers/{r['id']}.pdf").read_bytes()).hexdigest()==r['sha256'] for r in acq['sources']}
assert all(checks['archived_pdf_hashes_match'].values())
checks['selected_page_renders']=len(list((ROOT/'02_extractions/methods_review_pages').glob('*_page_*.png')))
assert checks['selected_page_renders']==12
checks['new_model_inference']=False
checks['checks_do_not_establish_novelty_or_independent_intent']=True
(ROOT/'07_logs/part_18_20_evidence_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
print('Frozen source hashes, four stress method metrics, fourteen evidence paths, twelve rendered pages: verified.')
