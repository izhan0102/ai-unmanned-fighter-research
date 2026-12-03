"""Build an evidence-bound contribution decision without new experiments."""
from pathlib import Path
from datetime import datetime, timezone
from fractions import Fraction
import hashlib,json,re
ROOT=Path(__file__).resolve().parents[1]
FOLDER=ROOT/'04_data/task_4_novelty_decision_v0_1'
OUT=ROOT/'03_notes/part_82_novelty_decision.md'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(rel):return json.loads((ROOT/rel).read_text(encoding='utf-8'))
def outward_pp(value,upper=False):
    scale=10000;x=value*100*scale
    units=-((-x.numerator)//x.denominator) if upper else x.numerator//x.denominator
    return ('-' if units<0 else '+')+f'{abs(units)//scale}.{abs(units)%scale:04d}'
def pair_pp(lo,hi):return '['+outward_pp(lo)+', '+outward_pp(hi,True)+']'
def check_rounding(lo,hi):
    lower=Fraction(outward_pp(lo))/100;upper=Fraction(outward_pp(hi,True))/100
    assert lower<=lo<=hi<=upper
    assert lo-lower<Fraction(1,1000000) and upper-hi<Fraction(1,1000000)
def main():
    data=json.loads((FOLDER/'decision.json').read_text(encoding='utf-8'))
    comparison_path='04_data/method_comparison_v0_1/comparison.json'
    comparison=read(comparison_path);prior=read('07_logs/part_81_comparison_checks.json')
    assert prior['passed'] and sha(ROOT/comparison_path)==prior['canonical_json_sha256']
    assert sha(ROOT/'03_notes/part_81_method_comparison.md')==prior['rendered_markdown_sha256']
    assert len(data['claims'])==9 and len({c['id'] for c in data['claims']})==9
    assert data['novel_method_paper']=='NO_GO_ON_CURRENT_EVIDENCE'
    assert data['established_novelty'] is False and data['exact_onset_method_proven_already_published'] is False
    assert {r['id'] for r in comparison['methods'] if r['status']=='primary_unreviewed_access_gap'}=={'P52','S42'}
    evidence=sorted({p for c in data['claims'] for p in c['evidence']})
    assert all((ROOT/p).is_file() for p in evidence)
    ap=read('06_experiments/results/paired_onset_ap_v0_1/result.json')
    auc=read('06_experiments/results/paired_onset_auc_bounds_v0_1/result.json')
    ablation=read('06_experiments/results/onset_structure_ablation_v0_1/result.json')
    deletion=read('06_experiments/results/paired_onset_ap_v0_1/group_deletion_sensitivity.json')
    details=read('06_experiments/results/paired_onset_ap_v0_1/details.json')
    assert len(details)==len(deletion['records'])==12
    macrolo=sum((Fraction(d['bounds']['difference']['lower_exact']) for d in details),Fraction())/12
    macrohi=sum((Fraction(d['bounds']['difference']['upper_exact']) for d in details),Fraction())/12
    assert [macrolo,macrohi]==[Fraction(v) for v in ap['paired_macro_exact']]
    removed='2018-07-30-16';remaining=[d for d in details if d['session']!=removed];assert len(remaining)==11
    droplo=sum((Fraction(d['bounds']['difference']['lower_exact']) for d in remaining),Fraction())/11
    drophi=sum((Fraction(d['bounds']['difference']['upper_exact']) for d in remaining),Fraction())/11
    reported=next(r for r in deletion['records'] if r['removed_session']==removed)
    assert abs(float(droplo)-reported['macro_lower'])<1e-15 and abs(float(drophi)-reported['macro_upper'])<1e-15
    assert macrolo>0 and drophi<0
    auclo,auchi=map(Fraction,auc['primary_macro_paired_exact']);assert auchi<0
    for lo,hi in ((macrolo,macrohi),(droplo,drophi),(auclo,auchi)):check_rounding(lo,hi)
    assert auc['independent_marginal_subtraction_macro_interval'][0]<0<auc['independent_marginal_subtraction_macro_interval'][1]
    assert ap['marginal_macro_outer_interval'][0]>0
    assert round(100*ablation['relative_width_reduction_from_temporal_constraint'],4)==0.6484
    assert ablation['sessions_where_temporal_order_resolves_otherwise_unidentified_sign']==0
    assert read('07_logs/part_78_ap_real_checks.json')['passed']
    text='''# Novelty decision and revised contribution

3 December 2026. **NO-GO for presenting the current work as a novel method. Conditional GO for a bounded empirical sensitivity study. Novelty is not established.** Task 4 is complete as a decision; the research objective of a defensible novel contribution remains unmet.

## Reason for the decision

The reviewed primary methods already contain the general common-label AUC rank contrast and the basic paired AP quadratic expression. Our additional onset constraints are specific implementation features whose originality remains unresolved. The measured temporal-order increment is weak on the current corpus, and its AP increment has not been measured. Correct code and a different constraint do not by themselves establish a substantial method contribution.

This is a judgement about the strength of the current claim, not a proof that every onset-constrained extension has already been published or is useless. The two unread close sources further prevent positive literature clearance. Even resolving those access gaps would not, by itself, supply the missing usefulness or annotation evidence.

## Revised contribution

'''
    text+='> '+data['revised_contribution']+'\n\n'+data['claim_limits']+'\n\n'
    text+='Working title: **'+data['working_title']+'**. It describes an empirical study and carries no first-in-literature claim. The [research question](../00_admin/research_question_v1_0.md) remains compatible with this narrower contribution; its retrospective status and metric choices remain unchanged.\n\n'
    text+='''## Supported observations

U includes an explicitly unlabelled training recording assigned zero. W excludes it and reweights labelled negatives to match U's class mass. Both use the fixed common preprocessing and objective from the control study. The unknown recording supplies no evaluation truth; its assigned zero label is an assumption.

The following ranges use the same frozen scores and the declared hypothetical onset contract. Endpoints are rounded outward to four decimal places in percentage points; the complete rational values remain in the result records. These are deterministic ranges, not confidence intervals or physical onset guarantees.

| Comparison | Paired range in percentage points | Interpretation within this contract |
| --- | --- | --- |
'''
    text+=f'| Full-cohort macro AP, U minus W | {pair_pp(macrolo,macrohi)} | Every allowed labeling favors U on this metric and recorded cohort. |\n'
    text+=f'| Macro AP after removing {removed} | {pair_pp(droplo,drophi)} | Every allowed labeling favors W on the remaining eleven sessions. |\n'
    text+=f'| Full-cohort macro AUC, U minus W | {pair_pp(auclo,auchi)} | The AUC comparison favors W. |\n'
    text+='''
All twelve one-session deletions were recorded. Each deletion changes only the evaluation aggregate; the existing held-out model fits and remaining scores stay fixed. Highlighting the dominant-session reversal describes a previously observed stress result; it is not a new held-out discovery and does not justify discarding that session. The AP and AUC comparisons summarize different ranking properties. Neither establishes deployment superiority.

Common-label pairing can be useful here: it identifies the macro AUC sign that the separate marginal outer range leaves unresolved. Both AP ranges already identify the same positive full-cohort sign. These observations support an application of an established evaluation principle; they do not establish our invention of that principle.

The additional temporal-order assumption reduces the AUC macro range width by 0.6484% beyond unordered pairing and adds zero session sign decisions. The earlier 32.6-fold comparison measures shared-label coupling because both marginal calculations already impose onset order. Constructed examples demonstrate capability, but cannot replace a justified empirical setting. The incremental AP effect of temporal order remains unknown.

## Claim decisions

| Claim | Decision | Reason |
| --- | --- | --- |
'''
    names={'REJECT_AS_NEW_GENERAL_IDEA':'Reject general originality','REJECT_AS_OUR_INVENTION':'Reject as our invention','NOT_ESTABLISHED_DO_NOT_PROMOTE':'Not established; do not promote','SUPPORTED_CONDITIONALLY_PRIORITY_UNASSESSED':'Supported conditionally; priority unassessed','UNSUPPORTED_BY_CURRENT_STUDY':'Unsupported generalization','UNSUPPORTED':'Unsupported','OUTSIDE_EVIDENCE_SCOPE':'Outside the evidence scope'}
    for c in data['claims']:
        text+=f"| {c['id']}: {c['claim']} | {names[c['decision']]} | {c['reason']} |\n"
    text+='\n## Conditions still unmet\n\n| Condition | Current status | Evidence gap |\n| --- | --- | --- |\n'
    for g in data['gates']:text+=f"| {g['gate']} | {g['current_status'].replace('_',' ').lower()} | {g['why']} |\n"
    text+='''
## What continues and what would change the decision

I close promotion of the current method as a novel contribution on the present evidence. I retain the derivations, checked solvers, negative results and empirical sensitivity finding. No new detector training, stronger LLM or larger parameter search follows from this decision.

The next planned task is a bounded assessment of practical decision usefulness under compatible assumptions. It must keep separate the usefulness of established pairing, the extra contribution from temporal restrictions, and sensitivity to recording-group composition. Existing outcomes are development evidence. Any new outcomes need a written design specifying the distinct question, justified inputs, comparator, metric and decision rule before inspection.

The conditional empirical route must also pass the planned annotation-evidence and external-data feasibility checks. It is not an instruction to begin an external experiment now. If additional value or a defensible annotation basis is not supported, I will retain the work as a reproducible sensitivity report and close this contribution branch. A negative result can be informative without being an original discovery.

Reopening a novel-method claim requires both a verified methodological distinction and useful evidence under justified assumptions. A larger effect, another dataset, a renamed method or a resolved access barrier alone is insufficient. I will not widen onset bands after seeing outcomes, select a favorable subset or present constructed cases as independent aircraft evidence.

The comparison and this judgement do not establish external validity or publication readiness. The scope remains offline unarmed UAV fault-monitoring evaluation; the original integrated fighter-development ambition is not achieved by these calculations.

## Evidence and reproducibility

The [structured decision](../04_data/task_4_novelty_decision_v0_1/decision.json) records all nine claims, four gates and continuation conditions. The [method comparison](part_81_method_comparison.md) supplies the primary-source distinctions; the [full-text review](part_80_closest_methods_full_text_review.md) records reading scope and unresolved access. The [decision checks](../07_logs/part_82_decision_checks.json) verify source links, comparison provenance, exact reconstruction of the AP ranges, outward rounding and consistency with the frozen ablation. They do not prove originality or independently reproduce the published methods.

'''
    text+='Evidence by claim:\n\n'
    for c in data['claims']:
        refs='; '.join(f'[{p}](../{p})' for p in c['evidence'])
        text+=f"- {c['id']}: {refs}.\n"
    text+='\nAutomated assistance is recorded. No new experiment, model fit or independent human replication occurred in this decision task. Previous source records and experiment results remain unchanged.\n'
    OUT.write_text(text,encoding='utf-8')
    input_paths=sorted(set(evidence+[comparison_path,'07_logs/part_81_comparison_checks.json','06_experiments/results/paired_onset_ap_v0_1/details.json']))
    report={'client_date':'2026-12-03','recorded_utc':datetime.now(timezone.utc).isoformat(),'passed':True,'claim_count':9,'gate_count':4,'decision_sha256':sha(FOLDER/'decision.json'),'generator_sha256':sha(Path(__file__)),'report_sha256':sha(OUT),'input_hashes':{p:sha(ROOT/p) for p in input_paths},'exact_ap_macro_reconstruction':True,'exact_deleted_ap_reconstruction':True,'all_single_deletions_recorded':12,'dominant_session':removed,'outward_percentage_point_ranges':{'macro_ap':pair_pp(macrolo,macrohi),'deleted_macro_ap':pair_pp(droplo,drophi),'macro_auc':pair_pp(auclo,auchi)},'conditional_support_separated_from_priority':True,'not_a_novelty_proof':True,'new_model_fits':0,'new_experiments':0}
    log=ROOT/'07_logs/part_82_decision_checks.json';log.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    links=[v for v in re.findall(r'\]\(([^)]+)\)',text) if not v.startswith('https://')]
    assert all((OUT.parent/v).is_file() for v in links)
    print(json.dumps({'passed':True,'claims':9,'gates':4,'internal_links_checked':len(links),'ranges':report['outward_percentage_point_ranges']}))
if __name__=='__main__':main()
