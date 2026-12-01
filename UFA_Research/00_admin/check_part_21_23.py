"""Recompute decisions and labels from frozen source snapshot; never overwrite runs."""
from pathlib import Path
import csv
import hashlib
import json
import math
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/span_evidence_v0_1'
SNAP=OUT/'source_snapshot'
sys.path.insert(0,str(SNAP/'06_experiments'))
from run_span_evidence_v0_1 import decisions, metrics
from metadata_recognizer_v2_4 import recognise


def lines(path):return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def independently_equal(raw,expected):
    candidate=json.loads(raw)
    if candidate['status']!=expected['status'] or set(candidate['reason_codes'])!=set(expected['reason_codes']):return False
    if candidate['status']!='record':return candidate['record'] is None
    return all((type(value) in (int,float) and type(candidate['record'][field]) in (int,float)
                and abs(candidate['record'][field]-value)<=1e-6) if type(value) in (int,float)
               else candidate['record'][field]==value for field,value in expected['record'].items())


def main():
    freeze=json.loads((ROOT/'00_admin/span_evidence_freeze_v0_1.json').read_text(encoding='utf-8'))
    checks={'frozen_live_hashes':{},'snapshot_hashes':{}}
    for name,digest in freeze['sha256'].items():
        checks['frozen_live_hashes'][name]=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
        checks['snapshot_hashes'][name]=hashlib.sha256((SNAP/name).read_bytes()).hexdigest()==digest
    assert all(checks['frozen_live_hashes'].values()) and all(checks['snapshot_hashes'].values())
    cases={r['case_id']:r for r in lines(SNAP/'04_data/span_evidence_v0_1/cases.jsonl')}
    rows=lines(OUT/'candidate_audit.jsonl')
    assert len(cases)==36 and len(rows)==100
    for row in rows:
        assert independently_equal(row['raw_output'],cases[row['case_id']]['expected'])==row['reference_correct']
        result=decisions(row['instruction'],row['raw_output'])
        assert all(row[key]==value for key,value in result.items())
    summary=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
    for split,methods in summary['by_split'].items():
        for method,value in methods.items():assert metrics([r for r in rows if r['split']==split],method)==value
    for family,methods in summary['by_family'].items():
        for method,value in methods.items():assert metrics([r for r in rows if r['family']==family],method)==value
    cached=lines(OUT/'cached_model_audit.jsonl')
    oldinputs={r['example_id']:r for r in lines(SNAP/'04_data/development_pilot_v0_1/inputs.jsonl')}
    oldrefs={r['example_id']:r for r in lines(SNAP/'04_data/development_pilot_v0_1/references.jsonl')}
    for row in cached:
        result=decisions(oldinputs[row['example_id']]['instruction'],row['raw_output'])
        assert all(row[key]==value for key,value in result.items())
        assert independently_equal(row['raw_output'],oldrefs[row['example_id']]['expected'])==row['reference_correct']
    for model,methods in summary['cached_model_replay'].items():
        for method,value in methods.items():assert metrics([r for r in cached if r['model']==model],method)==value
    checks['authored_decisions_replayed']=len(rows);checks['cached_decisions_replayed']=len(cached)
    checks['authored_labels_independently_recomputed']=True
    false_accepts=[r for r in rows if not r['reference_correct'] and r['accept']['span_evidence']]
    assert false_accepts==lines(OUT/'false_acceptances.jsonl') and len(false_accepts)==28
    checks['false_acceptances_preserved']=len(false_accepts)
    sensitivity=json.loads((OUT/'label_sensitivity.json').read_text(encoding='utf-8'))
    retained=[r for r in rows if r['split']=='challenge' and r['family']!='paraphrase']
    for method,value in sensitivity['metrics'].items():assert metrics(retained,method)==value
    assert len(retained)==84 and sensitivity['metrics']['span_evidence']['incorrect_accepted']==28
    checks['sensitivity_recomputed']=True
    plot=ROOT/'05_figures/span_evidence_v0_1'
    provenance=json.loads((plot/'provenance.json').read_text(encoding='utf-8'))
    assert hashlib.sha256((ROOT/provenance['source']).read_bytes()).hexdigest()==provenance['sha256']
    assert hashlib.sha256((ROOT/'06_experiments/report_span_evidence_v0_1.py').read_bytes()).hexdigest()==provenance['script_sha256']
    checks['figure_source_and_script_hashes_match']=True
    ledger=list(csv.DictReader((ROOT/'04_data/part_21_23_claim_ledger.csv').open(encoding='utf-8')))
    assert len(ledger)==8 and all((ROOT/r['evidence']).exists() for r in ledger)
    checks['new_claim_evidence_paths_checked']=len(ledger)
    acquisition=json.loads((ROOT/'07_logs/part_21_source_acquisition.json').read_text(encoding='utf-8'))
    checks['new_pdf_hashes']={r['id']:hashlib.sha256((ROOT/f"01_sources/papers/{r['id']}.pdf").read_bytes()).hexdigest()==r['sha256'] for r in acquisition['sources']}
    assert all(checks['new_pdf_hashes'].values())
    checks['tests']={}
    for file in ['test_span_evidence_v0_1.py','test_metadata_v2_4.py']:
        result=subprocess.run([sys.executable,str(ROOT/'06_experiments'/file)],capture_output=True,text=True)
        assert result.returncode==0,result.stdout+result.stderr
        checks['tests'][file]={'exit_code':result.returncode,'output':result.stdout+result.stderr}
    checks['candidate_gate_failed_as_reported']=summary['mechanical_evidence_suffices_gate_passed'] is False
    assert checks['candidate_gate_failed_as_reported']
    (ROOT/'07_logs/part_21_23_evidence_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print('Verified 17 live/snapshot hashes, 100 authored decisions, 72 cached decisions, 28 counterexamples, four PDFs, and both test suites.')


if __name__=='__main__':main()
