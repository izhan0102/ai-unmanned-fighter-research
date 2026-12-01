"""Post-hoc replay of known developer-visible candidates; primary run unchanged."""
from pathlib import Path
from collections import Counter
import hashlib
import json
from context_checker_v3 import inspect_response
from context_recognizer_v3 import recognise
from pilot_scoring import score_one

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/context_v3_development_replay'


def main():
    if OUT.exists():raise RuntimeError('Refusing to overwrite evidence')
    source=ROOT/'04_data/span_evidence_v0_1/cases.jsonl'
    rows=[]
    for line in source.read_text(encoding='utf-8').splitlines():
        case=json.loads(line)
        for candidate in case['candidates']:
            raw=json.dumps(candidate['output']);check=inspect_response(case['instruction'],raw)
            rows.append({'case_id':case['case_id'],'family':case['family'],'kind':candidate['kind'],
                'reference_correct':score_one(raw,case['expected'])['semantic_correct'],'decision':check['decision']})
    checks=[('negative_context_zero','Do not create a record for ALPHA: duration 0 seconds; height 12 feet AGL.'),
            ('positive_context_zero','Create a record for ALPHA: duration 0 seconds; height 12 feet AGL.')]
    summary={'scope':'Post-hoc known development candidate replay and explicit prohibition/value-validation distinction',
        'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'candidates':len(rows),
        'correct_accepted':sum(r['reference_correct'] and r['decision']=='agrees_with_baseline' for r in rows),
        'wrong_accepted':sum(not r['reference_correct'] and r['decision']=='agrees_with_baseline' for r in rows),
        'wrong_flagged':sum(not r['reference_correct'] and r['decision']=='flag' for r in rows),
        'unresolved_correct':sum(r['reference_correct'] and r['decision']=='unresolved' for r in rows),
        'unresolved_wrong':sum(not r['reference_correct'] and r['decision']=='unresolved' for r in rows),
        'polarity_value_scope':{name:recognise(text) for name,text in checks},
        'limit':'No-record is a prohibition, not an assertion that context quantities constitute a valid positive record'}
    assert summary['correct_accepted']==32 and summary['wrong_accepted']==0 and summary['wrong_flagged']==60
    assert summary['unresolved_correct']==summary['unresolved_wrong']==4
    assert summary['polarity_value_scope']['negative_context_zero']['interpretation']['status']=='no_record'
    assert summary['polarity_value_scope']['positive_context_zero']['covered'] is False
    OUT.mkdir()
    (OUT/'candidate_decisions.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows),encoding='utf-8')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print({k:summary[k] for k in ['candidates','correct_accepted','wrong_accepted','wrong_flagged','unresolved_correct','unresolved_wrong']})


if __name__=='__main__':main()
