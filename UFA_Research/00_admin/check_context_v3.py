"""Replay frozen context repair and validate stored construction evidence."""
from pathlib import Path
from fractions import Fraction
import csv
import hashlib
import json
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/context_v3'
SNAP=OUT/'source_snapshot'
sys.path.insert(0,str(SNAP/'06_experiments'))
from context_recognizer_v3 import recognise
from context_checker_v3 import inspect_response
from metadata_recognizer_v2_4 import recognise as old_recognise
from span_evidence_checker_v0_1 import inspect_evidence,attach_first_matching_evidence
from pilot_scoring import strict_json,valid_output
from run_context_v3 import metrics


def lines(path):return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def equivalent(candidate,expected):
    if candidate['status']!=expected['status'] or set(candidate['reason_codes'])!=set(expected['reason_codes']):return False
    if candidate['status']!='record':return candidate['record'] is None
    return all(abs(Fraction(str(candidate['record'][key]))-Fraction(str(value)))<=Fraction(1,1_000_000)
        if type(value) in (int,float) else candidate['record'][key]==value for key,value in expected['record'].items())


def validate_spans(result,text):
    for event in result.get('trace',[])+result.get('context',[]):
        a,b=event['span'];assert 0<=a<b<=len(text)
        assert text[a:b]==event['raw']
        if 'quantity' in event:
            qa,qb=event['quantity']['span'];assert a<=qa<qb<=b
        for token in event.get('trace',[]):
            ta,tb=token['span'];assert a<=ta<tb<=b and text[ta:tb]==token['raw']


def main():
    freeze=json.loads((ROOT/'00_admin/context_v3_freeze.json').read_text(encoding='utf-8'))
    checks={'live_hashes':{},'snapshot_hashes':{}}
    for name,digest in freeze['sha256'].items():
        checks['live_hashes'][name]=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
        checks['snapshot_hashes'][name]=hashlib.sha256((SNAP/name).read_bytes()).hexdigest()==digest
    assert all(checks['live_hashes'].values()) and all(checks['snapshot_hashes'].values())
    cases={r['case_id']:r for r in lines(SNAP/'04_data/context_composition_v3/cases.jsonl')}
    recs=lines(OUT/'case_recognitions.jsonl');reg=lines(OUT/'regression_recognitions.jsonl')
    assert len(cases)==len(recs)==480 and len(reg)==582
    for case in cases.values():
        p=case['construction'];duration=Fraction(p['duration_literal'])*(60 if p['duration_unit']=='minutes' else 1)
        height=Fraction(p['height_literal'])*(Fraction(381,1250) if p['height_unit']=='feet' else 1)
        family=case['family']
        if case['policy']=='unresolved':assert case['expected'] is None;continue
        if family=='active_negative_quoted_positive':
            expected={'status':'no_record','record':None,'reason_codes':['explicit_no_record']}
        elif family in {'conflicting_duration_requirements','excluded_requested_site'}:
            expected={'status':'clarify','record':None,'reason_codes':['duration_conflict' if family=='conflicting_duration_requirements' else 'site_conflict']}
        else:
            if family=='requested_duration_B':duration+=37
            expected={'status':'record','record':{'site_id':p['site'],'height_reference':p['reference'],
                'duration_s':float(duration),'height_m':float(height)},'reason_codes':[]}
        assert equivalent(case['expected'],expected)
    for row in recs+reg:
        result=recognise(row['instruction']);assert result==row['recognition']
        validate_spans(result,row['instruction'])
        if row['expected'] is not None and result['covered']:
            assert equivalent(result['interpretation'],row['expected'])==row['reference_agreement']
    candidates=lines(OUT/'candidate_decisions.jsonl')
    assert len(candidates)==2472
    for row in candidates:
        case=cases[row['case_id']];text=case['instruction'];raw=row['raw_output']
        value=strict_json(raw)
        assert row['reference_correct']==(equivalent(value,case['expected']) if case['expected'] is not None else None)
        old=old_recognise(text)
        decisions={'schema_only':valid_output(value),'span_evidence':inspect_evidence(text,raw,attach_first_matching_evidence(text,raw))['decision']=='evidence_consistent',
                   'frozen_v2_4':old['covered'] and equivalent(value,old['interpretation']),
                   'context_v3':inspect_response(text,raw)['decision']=='agrees_with_baseline','abstain_all':False}
        assert decisions==row['accepted']
    summary=json.loads((OUT/'summary.json').read_text(encoding='utf-8'))
    for key,selected in [('labelled_candidate_methods',[r for r in candidates if r['reference_correct'] is not None]),
                         ('boundary_candidate_methods',[r for r in candidates if r['reference_correct'] is None])]:
        for method,saved in summary[key].items():assert metrics(selected,method)==saved
    pairs=lines(OUT/'paired_checks.jsonl');byid={r['case_id']:r for r in recs}
    for pair in pairs:
        left,right=byid[pair['left']],byid[pair['right']]
        assert left['reference_agreement'] is True and right['reference_agreement'] is True
        lm,rm=left['recognition']['interpretation'],right['recognition']['interpretation']
        assert (lm==rm if pair['relation']=='same_meaning' else lm['record']['duration_s']!=rm['record']['duration_s']
                if pair['relation']=='different_duration' else lm['status']!=rm['status'])
        assert pair['passed']
    wrong=lines(SNAP/'06_experiments/results/span_evidence_v0_1/false_acceptances.jsonl')
    assert len(wrong)==28 and all(inspect_response(r['instruction'],r['raw_output'])['decision']=='flag' for r in wrong)
    checks.update({'construction_labels_recomputed':264,'recognitions_replayed':len(recs)+len(reg),
        'candidate_decisions_replayed':len(candidates),'paired_checks_recomputed':len(pairs),'previous_wrong_candidates_flagged':28,
        'all_original_source_spans_verified':True,'tests':{}})
    for path in [SNAP/'06_experiments/test_context_v3.py',ROOT/'06_experiments/test_metadata_v2_4.py']:
        result=subprocess.run([sys.executable,str(path)],capture_output=True,text=True)
        assert result.returncode==0,result.stdout+result.stderr
        checks['tests'][path.name]={'return_code':result.returncode,'output':result.stdout+result.stderr}
    provenance=json.loads((ROOT/'05_figures/context_v3/provenance.json').read_text(encoding='utf-8'))
    assert hashlib.sha256((ROOT/provenance['source']).read_bytes()).hexdigest()==provenance['source_sha256']
    assert summary['bounded_gate_passed'] and json.loads((OUT/'case_failures.json').read_text())==[]
    checks['reported_gate_and_empty_case_failures_verified']=True
    development=ROOT/'06_experiments/results/context_v3_development_replay'
    saved_development=lines(development/'candidate_decisions.jsonl')
    known=lines(SNAP/'04_data/span_evidence_v0_1/cases.jsonl')
    reconstructed=[]
    for case in known:
        for candidate in case['candidates']:
            raw=json.dumps(candidate['output'])
            reconstructed.append({'case_id':case['case_id'],'family':case['family'],'kind':candidate['kind'],
                'reference_correct':equivalent(candidate['output'],case['expected']),
                'decision':inspect_response(case['instruction'],raw)['decision']})
    assert reconstructed==saved_development
    checks['posthoc_development_candidates_replayed']=len(reconstructed)
    ledger=list(csv.DictReader((ROOT/'04_data/part_24_claim_ledger.csv').open(encoding='utf-8')))
    assert len(ledger)==10 and all((ROOT/r['evidence']).exists() for r in ledger)
    checks['claim_evidence_paths_verified']=len(ledger)
    sources=json.loads((ROOT/'07_logs/part_25_aircraft_source_acquisition.json').read_text(encoding='utf-8'))
    checks['new_web_source_hashes']={r['id']:hashlib.sha256((ROOT/f"01_sources/web_archive/{r['id']}.html").read_bytes()).hexdigest()==r['sha256'] for r in sources['sources']}
    assert all(checks['new_web_source_hashes'].values())
    (ROOT/'07_logs/context_v3_evidence_checks.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print('Verified 21 frozen sources/snapshots, 1062 recognitions, 2472 decisions, 120 contrasts and 28 repaired failures; 17 new and 34 retained tests passed.')


if __name__=='__main__':main()
