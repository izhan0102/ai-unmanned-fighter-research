"""Frozen candidate falsification and separately labelled cached-model replay."""
from pathlib import Path
from collections import Counter
import hashlib
import json
import platform
import statistics
import time
import psutil
from pilot_scoring import strict_json, valid_output, score_one
from metadata_recognizer_v2_4 import recognise
from metadata_validation_v2_4 import inspect_response
from span_evidence_checker_v0_1 import inspect_evidence, attach_first_matching_evidence

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/span_evidence_v0_1'
METHODS=['schema_only','frozen_agreement','span_evidence','combined','abstain_all']


def readlines(path):
    return [json.loads(line) for line in path.read_text(encoding='utf-8').splitlines()]


def contract_ok(raw):
    try:return valid_output(strict_json(raw))
    except (ValueError,TypeError,KeyError,OverflowError):return False


def decisions(text,raw):
    certificate=attach_first_matching_evidence(text,raw)
    evidence=inspect_evidence(text,raw,certificate)
    agrees=inspect_response(text,raw)['decision']=='agrees_with_baseline'
    consistent=evidence['decision']=='evidence_consistent'
    return {'certificate':certificate,'evidence':evidence,'accept':{'schema_only':contract_ok(raw),
            'frozen_agreement':agrees,'span_evidence':consistent,'combined':agrees and consistent,'abstain_all':False}}


def metrics(rows,method):
    accepted=[r for r in rows if r['accept'][method]]
    correct=sum(r['reference_correct'] for r in accepted)
    wrong=len(accepted)-correct
    return {'candidates':len(rows),'accepted':len(accepted),'correct_accepted':correct,'incorrect_accepted':wrong,
            'correct_withheld':sum(r['reference_correct'] and not r['accept'][method] for r in rows),
            'acceptance_fraction':len(accepted)/len(rows) if rows else None,
            'selective_error':wrong/len(accepted) if accepted else None}


def main():
    if OUT.exists():raise RuntimeError('Refusing to overwrite run')
    frozen=json.loads((ROOT/'00_admin/span_evidence_freeze_v0_1.json').read_text(encoding='utf-8'))
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in frozen['sha256'].items())
    OUT.mkdir()
    config={'date':'2026-12-01','new_model_inference':False,'trained_weights':False,'freeze':frozen,
            'python':platform.python_version(),'platform':platform.platform(),
            'certificate_origin':'first matching literal adapter; not model-produced',
            'timing':'five blocks, twenty passes per block; adapter plus decision time; excludes LLM generation and startup; not WCET',
            'initial_process_rss_bytes':psutil.Process().memory_info().rss}
    (OUT/'config_before_run.json').write_text(json.dumps(config,indent=2),encoding='utf-8')
    for name in frozen['sha256']:
        target=OUT/'source_snapshot'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes((ROOT/name).read_bytes())
    cases=readlines(ROOT/'04_data/span_evidence_v0_1/cases.jsonl')
    audit=[];recognitions=[]
    for case in cases:
        recognition=recognise(case['instruction'])
        recognitions.append({'case_id':case['case_id'],'split':case['split'],'family':case['family'],
            'covered':recognition['covered'],'reference_correct':score_one(json.dumps(recognition['interpretation']),case['expected'])['semantic_correct'] if recognition['covered'] else None})
        for candidate in case['candidates']:
            raw=json.dumps(candidate['output'])
            audit.append({'case_id':case['case_id'],'split':case['split'],'family':case['family'],'kind':candidate['kind'],
                'instruction':case['instruction'],'raw_output':raw,'reference_correct':score_one(raw,case['expected'])['semantic_correct'],
                **decisions(case['instruction'],raw)})
    # Existing raw model evidence, with no retries, re-prompting or output changes.
    inputs={r['example_id']:r for r in readlines(ROOT/'04_data/development_pilot_v0_1/inputs.jsonl')}
    refs={r['example_id']:r for r in readlines(ROOT/'04_data/development_pilot_v0_1/references.jsonl')}
    cached=[]
    for model,folder in [('small','qwen06b_json_development_v0_1'),('large','qwen4b_json_development_v0_2')]:
        for prediction in readlines(ROOT/f'06_experiments/results/{folder}/predictions.jsonl'):
            ident=prediction['example_id'];text=inputs[ident]['instruction'];raw=prediction['raw_output']
            assert not prediction.get('error')
            cached.append({'model':model,'example_id':ident,'source_run':folder,'raw_output':raw,
                          'reference_correct':score_one(raw,refs[ident]['expected'])['semantic_correct'],**decisions(text,raw)})
    timing={}
    # Measure methods separately, including witness construction in the evidence gate.
    operations={'schema_only':lambda r:contract_ok(r['raw_output']),
        'recognizer_only':lambda r:recognise(r['instruction']),
        'frozen_agreement':lambda r:inspect_response(r['instruction'],r['raw_output']),
        'span_evidence':lambda r:inspect_evidence(r['instruction'],r['raw_output'],attach_first_matching_evidence(r['instruction'],r['raw_output']))}
    challenge=[r for r in audit if r['split']=='challenge']
    for method,operation in operations.items():
        blocks=[]
        for _ in range(5):
            start=time.perf_counter_ns()
            for repeat in range(20):
                for row in challenge:operation(row)
            blocks.append((time.perf_counter_ns()-start)/(20*len(challenge)*1e6))
        timing[method]={'block_mean_ms_per_candidate':blocks,'median_of_block_means_ms':statistics.median(blocks)}
    summary={'scope':'Author-constructed candidate falsification; cached model replay separately; no unseen population claims',
        'new_model_inference':False,'authored_input_cases':len(cases),'authored_candidates':len(audit),
        'by_split':{split:{method:metrics([r for r in audit if r['split']==split],method) for method in METHODS} for split in ['development','challenge']},
        'by_family':{family:{method:metrics([r for r in audit if r['family']==family],method) for method in METHODS} for family in sorted({r['family'] for r in audit})},
        'recognizer_only_by_split':{split:{'inputs':sum(r['split']==split for r in recognitions),'covered':sum(r['split']==split and r['covered'] for r in recognitions),
            'reference_correct_covered':sum(r['split']==split and r['reference_correct'] is True for r in recognitions)} for split in ['development','challenge']},
        'cached_model_replay':{model:{method:metrics([r for r in cached if r['model']==model],method) for method in METHODS} for model in ['small','large']},
        'timing':timing,'final_process_rss_bytes':psutil.Process().memory_info().rss,
        'timing_resource_limit':'Whole Python analysis process RSS, not per-method peak or LLM memory; timing varies with machine load',
        'mechanical_evidence_suffices_gate_passed':not any(not r['reference_correct'] and r['accept']['span_evidence'] for r in challenge)}
    for name,rows in [('candidate_audit.jsonl',audit),('recognizer_only.jsonl',recognitions),('cached_model_audit.jsonl',cached)]:
        (OUT/name).write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows),encoding='utf-8')
    (OUT/'false_acceptances.jsonl').write_text(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in audit if not r['reference_correct'] and r['accept']['span_evidence']),encoding='utf-8')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    assert all(hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest for name,digest in frozen['sha256'].items())
    print(json.dumps({k:summary[k] for k in ['authored_input_cases','authored_candidates','by_split','mechanical_evidence_suffices_gate_passed']},indent=2))


if __name__=='__main__':main()
