"""Compare without repair; uncovered input yields a non-executing review request."""
import hashlib
from context_recognizer_v3 import recognise
from pilot_scoring import strict_json,valid_output,score_one


def inspect_response(instruction,raw_output):
    try:valid=valid_output(strict_json(raw_output))
    except (ValueError,TypeError,KeyError,OverflowError):valid=False
    if not valid:return {'decision':'flag','check':'output_contract_failure','recognition':None}
    result=recognise(instruction)
    if not result['covered']:return {'decision':'unresolved','check':'outside_declared_coverage','recognition':result}
    agrees=score_one(raw_output,result['interpretation'])['semantic_correct']
    return {'decision':'agrees_with_baseline' if agrees else 'flag',
            'check':'covered_agreement' if agrees else 'covered_disagreement','recognition':result,
            'limit':'Agreement with deterministic interpretation, not permission or independent truth'}


def review_request(instruction):
    result=recognise(instruction)
    if result['covered']:return {'state':'interpretation_available','interpretation':result['interpretation'],'recognition':result}
    return {'state':'needs_structured_input','original_text_sha256':hashlib.sha256(instruction.encode()).hexdigest(),
            'reason':result['reason'],'required_fields':['explicit_create_or_do_not_create','site_id',
                 'duration_value_and_unit','requested_height_value_and_unit','height_reference'],
            'values_prefilled':False,'downstream_action':'none',
            'limit':'Research clarification artifact; no operator study or aircraft integration'}
