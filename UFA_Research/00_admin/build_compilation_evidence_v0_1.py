"""Assemble traceable compilation evidence from completed studies; never fit."""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'09_compilation/v0_1'
S={
 'control':'06_experiments/results/alfa_class_mass_control_v0_1/result.json',
 'ap':'06_experiments/results/paired_onset_ap_v0_1/result.json',
 'ap_delete':'06_experiments/results/paired_onset_ap_v0_1/group_deletion_sensitivity.json',
 'auc':'06_experiments/results/paired_onset_auc_bounds_v0_1/result.json',
 'ablation':'06_experiments/results/onset_structure_ablation_v0_1/result.json',
 'usefulness':'06_experiments/results/decision_usefulness_v0_1/result.json',
 'timing':'04_data/onset_timing_evidence_v0_1/result.json',
 'timing_decision':'04_data/onset_timing_evidence_v0_1/assessment.json',
 'external':'06_experiments/results/external_recording_experiment_v1_0/result.json',
 'external_deletions':'06_experiments/results/external_recording_experiment_v1_0/group_deletion_views.json',
 'admission':'06_experiments/results/external_recording_experiment_v1_0/admission_before_fits.json',
 'quality':'04_data/external_recording_execution_v1_0/content_admission.json',
 'cohort':'04_data/external_recording_design_v1_0/cohort_before_features.json',
 'feature_records':'04_data/external_recording_execution_v1_0/feature_records.json',
 'novelty':'04_data/task_4_novelty_decision_v0_1/decision.json',
 'reading':'04_data/closest_methods_review_v0_1/reading_inventory.json'}
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value):(OUT/name).write_text(json.dumps(value,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def table(name,rows):
    with (OUT/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def pointer(value,path):
    for key in path.strip('/').split('/'):
        value=value[int(key)] if isinstance(value,list) else value[key]
    return value

def main():
    assert not (OUT/'claim_evidence.json').exists(),'Version existing compilation rather than overwrite'
    data={k:read(ROOT/p) for k,p in S.items()};facts=[]
    def fact(key,study,source,path,unit,scale=1):
        v=pointer(data[source],path)
        facts.append({'fact_id':key,'study':study,'source_path':S[source],'json_pointer':path,'operation':'pointer_times_scale','scale':scale,'value':v*scale,'unit':unit})
    fact('A01','ALFA original control','control','/evaluation_rows','telemetry_rows')
    fact('A02','ALFA original control','control','/comparisons/U_minus_W_ap/mean','AP_difference_percentage_points',100)
    fact('A03','ALFA onset sensitivity','ap','/rows','telemetry_rows')
    for i,suffix in [(0,'lower'),(1,'upper')]:
        fact('A04_'+suffix,'ALFA onset sensitivity','ap',f'/paired_macro_interval/{i}','AP_difference_percentage_points',100)
        fact('A05_'+suffix,'ALFA onset sensitivity','ap_delete',f'/records/2/macro_{suffix}','AP_difference_percentage_points',100)
        fact('A06_'+suffix,'ALFA onset sensitivity','auc',f'/primary_macro_paired_interval/{i}','AUC_difference_percentage_points',100)
    assert data['ap_delete']['records'][2]['removed_session']=='2018-07-30-16'
    fact('A07','ALFA onset sensitivity','auc','/uncertain_rows','ambiguous_telemetry_rows')
    fact('A08','ALFA ablation','ablation','/relative_width_reduction_from_temporal_constraint','percent_of_unordered_interval_width',100)
    fact('A09','ALFA ablation','ablation','/sessions_where_temporal_order_resolves_otherwise_unidentified_sign','session_decisions')
    fact('A10','ALFA pairing assessment','usefulness','/new_session_sign_decisions/0/count','additional_AUC_session_winners')
    fact('A11','ALFA pairing assessment','usefulness','/new_session_sign_decisions/2/count','additional_AP_session_winners')
    fact('T01','ALFA timestamp audit','timing','/annotation_files','status_CSV_files')
    fact('T02','ALFA timestamp audit','timing','/median_gap_ns','seconds_between_later_status_messages',1e-9)
    fact('E01','UAV-SEAD recording experiment','external','/primary_endpoint','AP_difference_percentage_points',100)
    fact('E02','UAV-SEAD recording experiment','external','/macro_differences/auc_U_minus_W','AUC_difference_percentage_points',100)
    for f in range(3):
        fact(f'E03_fold_{f}','UAV-SEAD recording experiment','external',f'/fold_differences/{f}/ap_U_minus_W','AP_difference_percentage_points',100)
        fact(f'E04_fold_{f}','UAV-SEAD recording experiment','external',f'/fold_differences/{f}/auc_U_minus_W','AUC_difference_percentage_points',100)
    for name,op in [('E05_lower','min'),('E05_upper','max')]:
        values=[r['mean_ap_U_minus_W'] for r in data['external_deletions'] if r['defined']]
        v=min(values) if op=='min' else max(values)
        facts.append({'fact_id':name,'study':'UAV-SEAD recording experiment','source_path':S['external_deletions'],'json_pointer':'/*/mean_ap_U_minus_W','operation':op+'_defined_then_times_scale','scale':100,'value':v*100,'unit':'dependent_deletion_AP_mean_percentage_points'})
    fact('E06','UAV-SEAD recording experiment','external','/selected','content_identities')
    fact('E07','UAV-SEAD recording experiment','external','/admitted','content_identities')
    fact('E08','UAV-SEAD recording experiment','external','/excluded','content_identities')
    fact('E09','UAV-SEAD recording experiment','external','/new_real_fits','real_fits')
    fact('E10','UAV-SEAD recording experiment','external','/group_deletion_views','dependent_deletion_views')
    F={r['fact_id']:r for r in facts}
    claims=[]
    def claim(key,status,text,limits,ids,evidence,section):claims.append({'claim_id':key,'status':status,'proposed_statement':text,'necessary_limits':limits,'fact_ids':ids,'evidence':evidence,'outline_section':section})
    claim('C01','observed_development_case','ALFA original-control mean AP(U)-AP(W) is positive, but a uniform benefit is unsupported.','46,967 fixed-label rows; adaptive previously inspected corpus; unknown labels are assumed, not verified.',['A01','A02'],[S['control'],'03_notes/part_67_controlled_result_and_decision.md','07_logs/part_67_class_mass_control_checks.json'],'Results')
    claim('C02','conditional_finite_contract','ALFA paired macro AP is positive throughout the declared onset-label set.','47,111 rows include 144 ambiguous boundary rows; hypothetical +/-0.2 s, fixed labels elsewhere; deterministic range, not physical coverage.',['A03','A04_lower','A04_upper','A07'],[S['ap'],'00_admin/paired_onset_ap_protocol_v0_1.md','07_logs/part_78_ap_real_checks.json'],'Results')
    claim('C03','conditional_group_stress','Deleting 2018-07-30-16 makes the entire ALFA AP range negative.','Evaluation-only deletion without refitting; no evidence the deleted group is faulty or invalid.',['A05_lower','A05_upper'],[S['ap_delete'],'03_notes/part_78_paired_ap_results.md'],'Results')
    claim('C04','conditional_metric_disagreement','ALFA macro AUC favours W despite the positive AP range.','Same declared label contract and fixed scores; metric disagreement does not select a deployment objective.',['A06_lower','A06_upper'],[S['auc'],S['ap']],'Results')
    claim('C05','conditional_ablation','Pairing adds session winner decisions; temporal order adds no further zero-margin AUC winners and only a small width reduction.','Four AUC and five AP pairing gains; the 32.6-fold outer-to-paired ratio does not isolate order; AP temporal increment unmeasured.',['A08','A09','A10','A11'],[S['ablation'],S['usefulness'],'07_logs/part_83_usefulness_checks.json'],'Fixed controls and conditional comparisons')
    claim('C06','measurement_limit','Later ALFA status-message gaps do not identify initial physical fault-to-message latency.','The pooled median is not each file sampling rate, a timing-width calibration or a refutation of the documented first-delay statement.',['T01','T02'],[S['timing'],S['timing_decision'],'03_notes/part_84_onset_timing_evidence.md','07_logs/part_84_timing_checks.json'],'Interpretation and limits')
    claim('C07','observed_external_admission','The frozen external cohort admits 107 of 113 identities after six unchanged sample-count exclusions.','64 labelled recordings supply evaluation truth; 43 unknown-only recordings are eligible for training folds; no replacements.',['E06','E07','E08'],[S['admission'],S['quality'],S['cohort'],S['feature_records']],'Data and annotation targets')
    claim('C08','observed_external_AP','On the admitted external cohort, AP(U)-AP(W) is negative in all three folds and all declared deletion means.','Fixed eight-predictor ridge experiment; selected source-annotated recordings; 49 dependent views include three empty deletions, not 49 independent replications.',['E01','E03_fold_0','E03_fold_1','E03_fold_2','E05_lower','E05_upper','E09','E10'],[S['external'],S['external_deletions'],'07_logs/part_87_external_execution_checks.json'],'Results')
    claim('C09','observed_metric_limit','The negative external macro AUC does not imply every fold AUC worsens.','Fold 1 AUC improves and fold 2 ties; AP consistency must not be transferred to AUC.',['E02','E04_fold_0','E04_fold_1','E04_fold_2'],[S['external'],'06_experiments/results/external_recording_experiment_v1_0/fold_metrics.json'],'Results')
    claim('C10','scope_limit','The two case studies do not establish a general inclusion benefit or a quantitative cross-dataset replication.','Different row/recording units, predictors, annotation targets and group proxies; no pooled effect, causal mechanism or population interval.',[],['00_admin/compilation_scope_v1_0.md','00_admin/research_question_v1_0.md','00_admin/external_recording_experiment_protocol_v1_0.md'],'Interpretation and limits')
    claim('C11','prior_art_attribution','Common-label AUC midrank contrasts and the paired AP quadratic foundation precede this project.','Li Appendix D and Carterette et al Section 3; targeted six-work review, two unresolved leads; no proof that every exact onset extension was previously published.',[],['03_notes/part_80_closest_methods_full_text_review.md','03_notes/part_81_method_comparison.md',S['reading']],'Closest work and attribution')
    claim('C12','claim_boundary','A new-method, physical-timing, operational or integrated-aircraft claim is not supported by the completed studies.','Computational checks do not establish originality, physical labels or independent personnel replication.',[],[S['novelty'],S['timing_decision'],'06_experiments/results/external_recording_experiment_v1_0/verified_completion.json'],'Reproducibility and conclusion boundaries')
    save('claim_evidence.json',{'date':'2026-12-04','claims':claims,'new_model_fits':0})
    table('claim_evidence.csv',[{**{k:v for k,v in r.items() if k not in {'fact_ids','evidence'}},'fact_ids':';'.join(r['fact_ids']),'evidence':';'.join(r['evidence'])} for r in claims])
    save('numerical_facts.json',facts);table('results_for_compilation.csv',facts)
    comparisons=[
      {'study':'ALFA original control','question':'Unknown-recording assumption beyond matched negative mass','evaluation_unit':'Telemetry row','evaluation_population':'46,967 fixed-label rows; 12 filename-session holdouts','unknown_training':'2,054-row explicitly unlabelled sequence; no unknown evaluation truth','features':'Existing retrospective feature cache; not causal online features','label_assumption':'Released labels outside boundary exclusions','group_proxy':'Filename session, not certified flight independence','fits':'36 completed Q/U/W fits; none in compilation','aggregation':'Equal-session AP differences; pooled ranking secondary','protocol':'00_admin/alfa_class_mass_control_protocol_v0_1.md'},
      {'study':'ALFA onset sensitivity','question':'Fixed-score comparison over hypothetical common labels','evaluation_unit':'Telemetry row','evaluation_population':'47,111 rows = 46,967 original + 144 boundary rows; 12 sessions','unknown_training':'Reuses frozen control-model scores; unknown sequence never evaluated','features':'No new feature extraction or fitting','label_assumption':'36 disjoint four-row monotone bands; hypothetical +/-0.2 seconds; fixed outside labels','group_proxy':'Same filename sessions; all single deletions without refit','fits':'Zero new fits for bounds','aggregation':'Equal-session extrema under product feasible set; not confidence intervals','protocol':'00_admin/paired_onset_ap_protocol_v0_1.md'},
      {'study':'UAV-SEAD recording experiment','question':'Unknown-only recording assumption beyond matched negative mass','evaluation_unit':'Distinct ULog content identity / whole recording','evaluation_population':'64 labelled: 43 Normal + 21 named anomaly; three held-out folds','unknown_training':'43 entirely unannotated admitted identities, only outside held-out date component','features':'Eight whole-recording gyro/acceleration norm summaries; no search','label_assumption':'Source file-level class; approximate ROIs do not provide precise onset','group_proxy':'Connected calendar dates across aliases, not certified flight independence','fits':'Nine completed Q/U/W fits; none in compilation','aggregation':'Equal-fold AP mean and all selected group-deletion means; no effect pooling with ALFA','protocol':'00_admin/external_recording_experiment_protocol_v1_0.md'}]
    table('study_comparison.csv',comparisons)
    content=data['feature_records']['records'];cohort=data['cohort']
    counts=[]
    for name,test in [('Normal',lambda r:r['label_state']=='labelled' and r['label']==0),('Named anomaly',lambda r:r['label_state']=='labelled' and r['label']==1),('Unannotated training pool',lambda r:r['label_state']=='unannotated')]:
        selected=sum(test(r) for r in cohort);admitted=sum(test(r) for r in content)
        counts.append({'category':name,'selected':selected,'admitted':admitted,'excluded':selected-admitted})
    table('external_admission_counts.csv',counts)
    table('external_fold_counts.csv',[{k:v for k,v in f.items() if not k.endswith('_ids')} for f in data['admission']['folds']])
    register=list(csv.DictReader((ROOT/'04_data/source_register.csv').open(encoding='utf-8-sig')));byid={r['id']:r for r in register}
    roles={'P54':('Reviewed complete 22-page v1 preprint','Appendix D paired AUC midrank endpoints'),'P57':('Reviewed complete eight-page paper','Section 3 Eq 2 paired AP, Eq 3 sufficient sign condition'),'P53':('Reviewed complete eight-page paper','Rank-biased precision residual bounds and targeted judging'),'P55':('Reviewed separate four-page technical note','Sample-based inferred AP, not P52 full article'),'P49':('Reviewed complete five-page v1 paper','Temporal tolerance and null analysis'),'P56':('Reviewed nine-page paper and four-page supplement','Latent timestamp-noise training; no UAV calibration transfer'),'P38R':('Reviewed complete six-page v2, same work as P38','ALFA source annotation timing; not a new distinct paper'),'P43':('Selected HTML sections IV V VI VIII and Tables II III','Source approximate annotations and observational recording context'),'P52':('Full CIKM article unreviewed; access gap','Do not infer capability or priority from P55 note'),'S42':('Primary methods unreviewed; verification/access gap','Secondary discovery lead only')}
    references=[]
    for id,(depth,role) in roles.items():
        row=byid[id];references.append({'source_id':id,'title':row['title'],'primary_url':row['url'],'review_scope_for_compilation':depth,'role':role,'scope_evidence':'03_notes/part_84_onset_timing_evidence.md' if id=='P38R' else '03_notes/part_56_uav_sead_methods_review.md' if id=='P43' else '03_notes/part_80_closest_methods_full_text_review.md'})
    table('reference_map.csv',references)
    figures=[
      {'id':'F1','placement':'Main ALFA results','path':'05_figures/paired_onset_ap_v0_1/paired_ap_bounds.png','purpose':'All session AP bounds and dominant-group influence; hypothetical onset contract'},
      {'id':'F2','placement':'Main external results','path':'05_figures/external_recording_experiment_v1_0/external_recording_results.png','purpose':'Distinct recording-level AP folds and dependent group deletions; not paired onset bounds'},
      {'id':'F3','placement':'Methods or appendix','path':'05_figures/onset_structure_ablation_v0_1/structure_ablation.png','purpose':'Separate incremental temporal constraint from common-label pairing'},
      {'id':'F4','placement':'Timing appendix','path':'05_figures/onset_timing_evidence_v0_1/annotation_spacing.png','purpose':'Later-message gaps; do not interpret as first-delay calibration'}]
    checks=['07_logs/part_67_class_mass_control_checks.json','07_logs/part_78_ap_real_checks.json','07_logs/part_83_usefulness_checks.json','07_logs/part_84_timing_checks.json','07_logs/part_87_external_execution_checks.json']
    paths=set(S.values())|{p for c in claims for p in c['evidence']}|{f['path'] for f in figures}|{r['scope_evidence'] for r in references}|set(checks)|{'04_data/source_register.csv','00_admin/compilation_scope_v1_0.md','09_compilation/v0_1/paper_outline.md'}
    assert all((ROOT/p).is_file() for p in paths),[p for p in paths if not (ROOT/p).is_file()]
    save('artifact_index.json',{'figures':figures,'checks':checks,'artifacts':[{'path':p,'bytes':(ROOT/p).stat().st_size,'sha256':sha(ROOT/p)} for p in sorted(paths)]})
    save('generation_record.json',{'date':'2026-12-04','generated_utc':datetime.now(timezone.utc).isoformat(),'script_sha256':sha(Path(__file__)),'source_json_paths':S,'facts':len(facts),'claims':len(claims),'new_model_fits':0,'new_primary_papers_read':0,'new_source_acquisitions':0,'new_physical_experiments':0})
    save('readiness.json',{'date':'2026-12-04','task_10_evidence_outline':'COMPLETE_PENDING_CONSISTENCY_CHECK','bounded_report_drafting':'POSSIBLE_WITH_DECLARED_LIMITS','manuscript_written':False,'submission_ready':False,'novel_method_claim':'NO_GO_ON_CURRENT_EVIDENCE','novelty_established':False,'timing_physical_coverage_established':False,'quantitative_cross_dataset_replication':False,'general_policy_benefit_supported':False,'remaining_items':[{'item':'Resolve close-source methods access or keep the related-work comparison explicitly bounded','status':'UNRESOLVED_PRIMARY_REVIEW','sources':['P52','S42']},{'item':'Assess empirical distinction from closest work without presenting established foundations as inventions','status':'UNESTABLISHED_PRIORITY'},{'item':'Produce manuscript prose only after claim and scope review','status':'NOT_STARTED_IN_THIS_TASK'},{'item':'Choose a suitable empirical-study venue and check its current requirements before formatting or submission','status':'NOT_SELECTED_OR_CHECKED'},{'item':'Render and verify the final manuscript, references, captions and assistance statement','status':'DEFERRED_UNTIL_MANUSCRIPT_EXISTS'}],'closed_experiment_branches':['ALFA class-mass diagnostic','UAV-SEAD nine-fit recording experiment'],'new_fits_for_compilation':0})
    print(json.dumps({'claims':len(claims),'facts':len(facts),'source_artifacts_hashed':len(paths),'figures_indexed':len(figures),'new_fits':0},indent=2))

if __name__=='__main__':main()
