"""Evaluate frozen role repair, contrasts and prior regression sets. No inference."""
from pathlib import Path
from fractions import Fraction
from collections import Counter
import hashlib
import json
import platform
import time
from context_recognizer_v3 import recognise
from context_checker_v3 import inspect_response,review_request
from metadata_recognizer_v2_4 import recognise as old_recognise
from span_evidence_checker_v0_1 import inspect_evidence,attach_first_matching_evidence
from pilot_scoring import strict_json,valid_output,score_one

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/context_v3'
METHODS=['schema_only','span_evidence','frozen_v2_4','context_v3','abstain_all']


def lines(path):return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def same(raw,expected):return score_one(raw,expected)['semantic_correct']


def metrics(rows,method):
    labelled=[r for r in rows if r['reference_correct'] is not None]
    accepted=[r for r in labelled if r['accepted'][method]]
    wrong=sum(not r['reference_correct'] for r in accepted)
    return {'candidates':len(rows),'labelled_candidates':len(labelled),'accepted_labelled':len(accepted),
            'correct_accepted':len(accepted)-wrong,'incorrect_accepted':wrong,
            'correct_withheld':sum(r['reference_correct'] and not r['accepted'][method] for r in labelled),
            'acceptance_fraction_labelled':len(accepted)/len(labelled) if labelled else None,
            'selective_error':wrong/len(accepted) if accepted else None,
            'accepted_unlabelled_boundary':sum(r['reference_correct'] is None and r['accepted'][method] for r in rows)}


def case_summary(rows):
    return {'inputs':len(rows),'covered':sum(r['recognition']['covered'] for r in rows),
            'reference_agreeing_covered':sum(r['reference_agreement'] is True for r in rows),
            'wrong_covered_interpretations':sum(r['reference_agreement'] is False for r in rows),
            'runtime_errors':sum(bool(r['runtime_error']) for r in rows)}


def evaluate_case(case,pool):
    error=None
    try:recognition=recognise(case['instruction'])
    except Exception as exception:
        error=f'{type(exception).__name__}: {exception}'
        recognition={'covered':False,'interpretation':None,'reason':error}
    expected=case.get('expected')
    return {'pool':pool,'case_id':case['case_id'],'family':case.get('family'),
            'instruction':case['instruction'],'expected':expected,'policy':case.get('policy','labelled'),
            'recognition':recognition,'runtime_error':error,
            'reference_agreement':same(json.dumps(recognition['interpretation']),expected)
                if recognition['covered'] and expected is not None else None}


def main():
    if OUT.exists():raise RuntimeError('Refusing to overwrite an archived run')
    freeze=json.loads((ROOT/'00_admin/context_v3_freeze.json').read_text(encoding='utf-8'))
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in freeze['sha256'].items())
    OUT.mkdir()
    config={'date':'2026-12-01','python':platform.python_version(),'new_model_inference':False,'model_training':False,
            'scope':'Frozen author-constructed role-composition evaluation and development regressions','freeze':freeze}
    (OUT/'config_before_run.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
    for name in freeze['sha256']:
        target=OUT/'source_snapshot'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/name).read_bytes())
    start=time.perf_counter()
    cases=lines(ROOT/'04_data/context_composition_v3/cases.jsonl')
    newrows=[];candidates=[]
    for case in cases:
        # Arithmetic independent of the Decimal generator, but not independent language annotation.
        p=case['construction'];d=Fraction(p['duration_literal'])*(60 if p['duration_unit']=='minutes' else 1)
        h=Fraction(p['height_literal'])*(Fraction(381,1250) if p['height_unit']=='feet' else 1)
        assert d==Fraction(p['duration_s_decimal']) and h==Fraction(p['height_m_decimal'])
        row=evaluate_case(case,'new_composition');newrows.append(row)
        old=old_recognise(case['instruction'])
        for candidate in case['candidates']:
            raw=json.dumps(candidate['output']);certificate=attach_first_matching_evidence(case['instruction'],raw)
            weak=inspect_evidence(case['instruction'],raw,certificate)
            v3=inspect_response(case['instruction'],raw)
            candidates.append({'case_id':case['case_id'],'family':case['family'],'policy':case['policy'],
                'kind':candidate['kind'],'raw_output':raw,
                'reference_correct':same(raw,case['expected']) if case['expected'] is not None else None,
                'accepted':{'schema_only':valid_output(strict_json(raw)),
                    'span_evidence':weak['decision']=='evidence_consistent',
                    'frozen_v2_4':old['covered'] and same(raw,old['interpretation']),
                    'context_v3':v3['decision']=='agrees_with_baseline','abstain_all':False}})
    # Paired composition and semantic contrast checks.
    groups={index:{r['family']:r for r in newrows if r['case_id'].startswith(f'V3-{index:02}-')} for index in range(1,25)}
    pairs=[]
    for index,group in groups.items():
        for a,b,relation in [('composition_order_A','composition_order_B','same_meaning'),
             ('requested_duration_A','requested_duration_B','different_duration'),
             ('active_positive_quoted_negative','active_negative_quoted_positive','different_status'),
             ('equal_duration_requirements','conflicting_duration_requirements','different_status'),
             ('excluded_other_site','excluded_requested_site','different_status')]:
            left,right=group[a],group[b]
            passed=left['reference_agreement'] is True and right['reference_agreement'] is True
            if passed:
                lm,rm=left['recognition']['interpretation'],right['recognition']['interpretation']
                passed=(lm==rm if relation=='same_meaning' else
                    lm['record']['duration_s']!=rm['record']['duration_s'] if relation=='different_duration' else lm['status']!=rm['status'])
            pairs.append({'context_index':index,'left':left['case_id'],'right':right['case_id'],'relation':relation,'passed':bool(passed)})
    regressions=[]
    for case in lines(ROOT/'04_data/span_evidence_v0_1/cases.jsonl'):
        regressions.append(evaluate_case(case,'known_span_development'))
    oldinputs={r['example_id']:r for r in lines(ROOT/'04_data/development_pilot_v0_1/inputs.jsonl')}
    for ref in lines(ROOT/'04_data/development_pilot_v0_1/references.jsonl'):
        regressions.append(evaluate_case({'case_id':ref['example_id'],'family':ref['family'],'expected':ref['expected'],
            'instruction':oldinputs[ref['example_id']]['instruction']},'original_development'))
    stressinputs={r['case_id']:r for r in lines(ROOT/'04_data/frozen_stress_v0_1/inputs.jsonl')}
    for ref in lines(ROOT/'04_data/frozen_stress_v0_1/references.jsonl'):
        regressions.append(evaluate_case({**ref,'instruction':stressinputs[ref['case_id']]['instruction']},'earlier_construction'))
    known_false=lines(ROOT/'06_experiments/results/span_evidence_v0_1/false_acceptances.jsonl')
    fixed=[]
    for row in known_false:
        check=inspect_response(row['instruction'],row['raw_output'])
        fixed.append({'case_id':row['case_id'],'kind':row['kind'],'new_decision':check['decision'],'check':check['check']})
    review_examples=[{'instruction':text,**review_request(text)} for text in [
        'Please log a survey for ALPHA.',cases[0]['instruction'],
        'If approved, create a survey metadata record for ALPHA with some suitable height.']]
    labelled=[r for r in newrows if r['expected'] is not None];boundary=[r for r in newrows if r['expected'] is None]
    regsummary={pool:case_summary([r for r in regressions if r['pool']==pool]) for pool in sorted({r['pool'] for r in regressions})}
    summary={'scope':config['scope'],'new_model_inference':False,'new_labelled':case_summary(labelled),'new_boundary':case_summary(boundary),
        'labelled_candidate_methods':{m:metrics([r for r in candidates if r['reference_correct'] is not None],m) for m in METHODS},
        'boundary_candidate_methods':{m:metrics([r for r in candidates if r['reference_correct'] is None],m) for m in METHODS},
        'by_family':{f:{'cases':case_summary([r for r in newrows if r['family']==f]),
            'methods':{m:metrics([r for r in candidates if r['family']==f],m) for m in METHODS}} for f in sorted({r['family'] for r in newrows})},
        'paired_checks':{'scheduled':len(pairs),'passed':sum(r['passed'] for r in pairs)},'regressions':regsummary,
        'previous_wrong_span_candidates':{'total':len(fixed),'flagged':sum(r['new_decision']=='flag' for r in fixed),
            'unresolved':sum(r['new_decision']=='unresolved' for r in fixed),'still_accepted':sum(r['new_decision']=='agrees_with_baseline' for r in fixed)},
        'analysis_elapsed_s':time.perf_counter()-start,
        'timing_limit':'Whole analysis wall time includes all methods/regressions; not model latency or per-method/WCET measurement'}
    summary['bounded_gate_passed']=(summary['new_labelled']['reference_agreeing_covered']==264 and summary['new_boundary']['covered']==0
        and summary['labelled_candidate_methods']['context_v3']['incorrect_accepted']==0 and summary['labelled_candidate_methods']['context_v3']['correct_accepted']==264
        and summary['paired_checks']['passed']==120 and summary['previous_wrong_span_candidates']['flagged']==28
        and regsummary['known_span_development']['reference_agreeing_covered']==32
        and regsummary['original_development']['reference_agreeing_covered']==27
        and regsummary['earlier_construction']['reference_agreeing_covered']==390 and regsummary['earlier_construction']['covered']==390
        and all(not r['runtime_error'] for r in newrows+regressions))
    for name,rows in [('case_recognitions.jsonl',newrows),('candidate_decisions.jsonl',candidates),('paired_checks.jsonl',pairs),
                      ('regression_recognitions.jsonl',regressions),('previous_wrong_candidates.jsonl',fixed),('review_examples.jsonl',review_examples)]:
        (OUT/name).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    failures=[r for r in newrows if r['runtime_error'] or r['expected'] is not None and r['reference_agreement'] is not True or r['expected'] is None and r['recognition']['covered']]
    (OUT/'case_failures.json').write_text(json.dumps(failures,indent=2),encoding='utf-8')
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in freeze['sha256'].items())
    print(json.dumps({k:v for k,v in summary.items() if k not in {'by_family','boundary_candidate_methods'}},indent=2))


if __name__=='__main__':main()
