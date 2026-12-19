# AI-driven unmanned aircraft research

**Assessing AI Control in Unmanned Fighter Jet Trials: What Can Flight Records Establish?**

[Final manuscript](UFA_Research/09_compilation/aircraft_final/Preprint.pdf) | [Research package](UFA_Research/09_compilation/aircraft_final/Study-final.zip) | [Reproduction instructions](UFA_Research/09_compilation/aircraft_final/README.md) | [Internal review](UFA_Research/09_compilation/aircraft_final/REVIEW.md)

The final manuscript consolidates the earlier drafts and corrects the experimental release rule. It distinguishes fighter trial evidence from proxy timing experiments. Earlier entries below are retained for provenance.

**Which Flight Log Window Should We Request?** | [Updated paper](UFA_Research/09_compilation/aircraft_v3/Preprint.pdf) | [Code and data](UFA_Research/09_compilation/aircraft_v3/README.md) | [Download study](UFA_Research/09_compilation/aircraft_v3/Study-v3.zip)

I derive an exact rule for requesting one additional count from an incomplete flight record and a joint rule under symmetric bounds. I tested both the guarantees and their limits. The archive experiments use artificially masked UAV timing records. Earlier versions follow below.

**Evidence and Uncertainty in AI-Controlled Uncrewed Aircraft** | [Revised paper](UFA_Research/09_compilation/aircraft_v2/Preprint.pdf) | [Study package](UFA_Research/09_compilation/aircraft_v2/Study-v2.zip) | [Independent review sheet and instructions](UFA_Research/09_compilation/aircraft_v2/Review-v2.zip)

The [23-report revision](UFA_Research/09_compilation/aircraft_v2/README.md) supersedes the initial nine-report draft. It identifies two partial disclosures of AI control time and examines why matching aircraft, functions and time windows matters. Human verification remains open. Earlier entries below preserve the research history.

**AI and Unmanned Fighter Aircraft** | [Read the paper](UFA_Research/09_compilation/aircraft_v1/Preprint.pdf) | [Download the study](UFA_Research/09_compilation/aircraft_v1/Aircraft-study.zip) | [Inspect the evidence](UFA_Research/09_compilation/aircraft_v1/reports.json)

The new [aircraft study](UFA_Research/09_compilation/aircraft_v1/README.md) examines nine flight reports across five countries. Four describe an uncrewed aircraft carrying out an automated flight function. One explicitly attributes that combination to AI. The paper distinguishes public reporting from aircraft performance and keeps the UAV data examples separate.

**19 December 2026** | [Read the paper](UFA_Research/09_compilation/paper_v1/Preprint.pdf) | [Publication kit](UFA_Research/09_compilation/paper_v1/Publication-kit.zip) | [Calculations and limits](UFA_Research/03_notes/part_91_weight_sensitivity_and_manuscript.md)

Moving five percentage points of evaluation weight between two ALFA sessions can make both AP and ROC AUC favour either training policy, depending on the direction. Every session remains in the analysis. The [six manuscript layouts](UFA_Research/09_compilation/paper_v1/README.md) report an exploratory result on offline UAV fault data. No priority, aircraft capability or publication status is claimed.

Portable external replay, 4 December 2026: a [94 KB ZIP](UFA_Research/08_reproducibility/external_recording_replay_v0_1.zip) verifies derived features, nine saved parameter sets, objectives, scores and all 49 declared deletion views using only Python standard-library arithmetic. Isolated replay reproduces AP(U)-AP(W) **-5.1472 percentage points**; specified changed-score, rehashed-feature and existing-output tests fail as required. [Part 90](UFA_Research/03_notes/part_90_portable_external_result_replay.md) records checks and limits. No new model was fitted; raw feature extraction and novelty are not established by this replay.

Literature follow-up, 4 December 2026: the [version 0.2 addendum](UFA_Research/09_compilation/v0_2/literature_addendum.md) records one additional eight-page primary reading, a byte-identical mirror of the earlier four-page note, and a new potentially close 2026 preprint. The original two full-text gaps remain; the new preprint is also unreviewed in full. Retrieval and base-snapshot checks pass. The original compilation and numerical results are preserved; novelty remains unestablished and no model was refitted.

Task 10 completed, 4 December 2026: the [compilation evidence outline](UFA_Research/09_compilation/v0_1/README.md) connects twelve qualified claims, 31 numerical facts, ten reference entries and four existing figures. Source pointers and 39 artifact hashes pass checks. The original 46,967-row ALFA control, its 47,111-row onset analysis and the separate 64-recording external evaluation remain distinct. The [remaining gates](UFA_Research/03_notes/part_88_compilation_evidence.md) preserve unresolved literature, timing and novelty limits. This is ready for bounded report drafting, not a completed manuscript or submission-ready novel-method claim.

Task 9 completed, 4 December 2026: the [frozen external recording experiment](UFA_Research/03_notes/part_87_external_recording_results.md) admits 64 labelled and 43 unannotated recordings after six unchanged quality exclusions. Nine planned fits give AP(U)-AP(W) **-5.1472 percentage points**, negative in all three folds and all 49 declared group-deletion means. Separate feature, parameter, objective and exact rank-metric checks pass. This is a descriptive negative result for the curated cohort; no tuning or redraw followed. The branch is closed; novelty and aircraft capability remain unestablished.

Tasks 7 and 8, 3 December 2026: [external content qualification](UFA_Research/03_notes/part_85_external_content_qualification.md) verifies six pilot paths; one fails the unchanged 256-row rule, so qualification is conditional. The [frozen external experiment](UFA_Research/03_notes/part_86_frozen_external_experiment.md) selects 68 labelled and 45 unannotated identities with three separated folds. Hashes, exclusion rules and prospective memberships pass checks. Nine fits are planned; no external predictors, fits or predictive results have been produced. Novelty remains unestablished.

Tasks 5 and 6, 3 December 2026: [conditional decision usefulness](UFA_Research/03_notes/part_83_decision_usefulness.md) shows shared labels add four AUC and five AP session winner decisions, while temporal order adds no further zero-margin AUC winners. The [timing-evidence investigation](UFA_Research/03_notes/part_84_onset_timing_evidence.md) verifies released status-message spacings but cannot calibrate first-fault latency. The present branch is retained as a conditional sensitivity report; physical timing coverage and a novel-method claim remain unsupported.

Task 4 decision, 3 December 2026: **no-go for a novel-method claim on current evidence; conditional continuation for a bounded empirical sensitivity study.** The [claim-by-claim decision](UFA_Research/03_notes/part_82_novelty_decision.md) revises the contribution, records four unmet conditions and specifies when the branch should close or a stronger claim could be reconsidered. Novelty remains unestablished. Prior calculations are retained.

Task 3 completed on 3 December 2026: the [method comparison](UFA_Research/03_notes/part_81_method_comparison.md) covers six reviewed primary works, five project calculations and two unresolved leads. It records targets, assumptions, guarantees, costs, limitations and conditions for fair comparisons. A [structured source](UFA_Research/04_data/method_comparison_v0_1/comparison.json) and checked generator preserve the table; the task 4 novelty decision remains open.

Task 2 core review, 3 December 2026: [six primary works read in full](UFA_Research/03_notes/part_80_closest_methods_full_text_review.md) establish explicit prior work for common-label AUC rank contrasts and quadratic paired AP. Those general ideas cannot be claimed as this project's inventions. Two close primary leads remain unreviewed because of access barriers; this is not novelty clearance. Exact source versions, reading coverage and rejected downloads are documented.

Research question fixed on 3 December 2026: [study specification version 1.0](UFA_Research/00_admin/research_question_v1_0.md) defines the paired fault-monitoring comparison, onset-label assumptions, metrics, sign rules and recording-group stress analysis. This completes task 1 of the ten-step plan. The definition follows inspected results; novelty review, realistic timing evidence and external evaluation remain separate tasks.

Latest verified extension: [paired AP onset bounds](UFA_Research/03_notes/part_78_paired_ap_results.md) use the same frozen scores and no new model fits. Across the declared label contract, macro AP difference is +1.489 to +1.576 percentage points. Removing the dominant session makes the entire range negative (-0.677 to -0.628 points), so boundary timing within this contract does not explain away the reversal. Full real enumeration and exact endpoint checks pass. [Part 79](UFA_Research/03_notes/part_79_ap_prior_art_and_decision.md) retains this as a bounded sensitivity result; methodological novelty and external validation remain unestablished.

Updated contribution assessment: the [temporal-structure ablation](UFA_Research/03_notes/part_74_temporal_structure_ablation.md) isolates only **0.6484% additional interval-width reduction** beyond common-label pairing, with no additional real session sign decisions. The earlier 32.6-fold comparator does not isolate temporal structure. [Part 76](UFA_Research/03_notes/part_76_temporal_capability_and_contribution_decision.md) preserves the valid mathematics and constructed capability examples but defers this as the main novel contribution on current evidence. This updated interpretation supersedes stronger readings of the candidate assessment below; novelty remains unestablished.

Current technical candidate: [exact paired AUC bounds under uncertain onsets](UFA_Research/03_notes/part_73_method_candidate_and_novelty_status.md). A [derivation](UFA_Research/03_notes/part_71_exact_paired_onset_auc_derivation.md), exact solver and exhaustive checks support a specific evaluation-method candidate. On the frozen-score case study, shared-label bounds are 32.6 times narrower than separate marginal subtraction and resolve a macro comparison that the outer interval cannot. This is under a hypothetical onset contract; first-in-literature novelty remains provisional, especially pending a potentially close primary source.

Runnable artifact: [standalone score-replay ZIP](UFA_Research/08_reproducibility/uav_policy_score_replay_v0_1.zip) needs only Python 3.10+ and no local feature cache. [Part 68](UFA_Research/03_notes/part_68_standalone_score_replay.md) records successful isolated execution and tamper rejection; [Part 69](UFA_Research/03_notes/part_69_numerical_sensitivity_and_research_status.md) reports all six precision checks. The positive mean and sign-reversing group-deletion conclusion persist at every declared level. This improves reproducibility; it does not establish novelty or aircraft capability.

Current completed result: the [controlled research brief](UFA_Research/03_notes/controlled_research_result_brief_v0_1.md) reports 36 fixed three-arm fits. Matching class mass does not reproduce the inclusion effect, but its positive mean is dominated by one recorded group and reverses when that group is omitted. All predictions and ranking metrics passed independent calculation checks. The specified model branch is closed; this supports a bounded empirical sensitivity study, not a novel detector or aircraft-development claim. Earlier design-only entries below describe historical status before execution.

Current contribution decision: [Parts 61–65](UFA_Research/03_notes/part_65_novelty_go_no_go.md) give **no-go for a new-method claim** and a conditional continuation as an empirical sensitivity study. Nine-source comparison and an eight-claim ledger rule out generic novelty claims. A measured class-mass confound motivates one fixed follow-up protocol; its 36 planned fits have not been run. Novelty and external predictive validity remain unestablished.

Latest: [Parts 56–60 external dataset audit](UFA_Research/03_notes/part_60_external_experiment_decision.md) reproduces all six UAV-SEAD class counts and resolves the 1,404/1,396 difference through multiple class membership. Exact source-path joins, missing/empty objects, annotation semantics and remote duplicate identities are documented and independently checked. This is a second-corpus readiness audit, not external predictive validation; no new models were fitted.

Latest completed batch: [Parts 53–55 robustness results](UFA_Research/03_notes/part_54_robustness_results.md) extends the offline uncertain-label study with 44 new fixed statistical fits, 24 reused reference fits and two passing negative controls. Independent calculations reproduce saved predictions exactly. Mean AP effects persist across families/grouping rules, but individual harms and lower pooled ROC-AUC prevent policy-superiority claims. [External dataset screening](UFA_Research/03_notes/part_55_external_dataset_feasibility.md) records unresolved compatibility gates; no external validation or novelty is established. Qwen weights remain unchanged.

I use this repository to organise my literature review, evidence checks, calculations, and research plans on unmanned aircraft and the limits of AI-driven aviation systems.

I am developing the project in stages. My current work measures unknown-input policy sensitivity with a fixed offline statistical baseline on public civil-UAV recordings, following preprocessing and source-identity audits. Earlier pilots concern bounded aviation instructions and simulated engine maintenance. I have not established a novel main contribution, built a flight simulator or demonstrated an aircraft-development solution. I distinguish published results, my calculations, proposed experiments, and unresolved questions throughout the archive.

## Start here

- [Paired prediction results, mixed effects and aggregate sensitivity](UFA_Research/03_notes/part_52_paired_prediction_results_and_influence.md)

- [Annotation consistency gate and fixed offline baseline design](UFA_Research/03_notes/part_51_annotation_gate_and_fixed_baseline_design.md)

- [Full-population annotation-policy effect and fold-label-invariant result](UFA_Research/03_notes/part_50_population_policy_and_fold_topology.md)

- [Actual-input replay of the unknown-to-zero-label branch](UFA_Research/03_notes/part_49_annotation_function_replay.md)

- [Evidence manifest and the annotation-policy question](UFA_Research/03_notes/part_48_evidence_manifest_and_annotation_question.md)

- [Closer prior art and a public code artifact](UFA_Research/03_notes/part_47_closer_prior_art_and_public_artifact.md)

- [Second-recording content replication](UFA_Research/03_notes/part_46_second_recording_replication.md)

- [Payload mismatch follow-up and research decision](UFA_Research/03_notes/part_45_payload_diagnostic_and_research_decision.md)

- [Verified message-content correspondence case](UFA_Research/03_notes/part_44_verified_content_correspondence_case.md)

- [Raw-name correspondence and the reproduction gate](UFA_Research/03_notes/part_43_raw_name_correspondence_and_reproduction_gate.md)

- [Evaluation-method review and bounded ALFA directory audit](UFA_Research/03_notes/part_42_evaluation_review_and_alfa_directory_audit.md)

- [Offline fault-study feasibility, prior-art overlap and gates before fitting](UFA_Research/03_notes/part_41_offline_fault_study_feasibility.md)

- [Export explanation review and decision to retain clocks as supporting work](UFA_Research/03_notes/part_40_export_review_and_scope_decision.md)

- [Clock contract, complete-series effects and five-step evidence review](UFA_Research/03_notes/part_39_clock_contract_validation_and_sensitivity.md)

- [Raw-recording timestamp trace](UFA_Research/03_notes/part_38_raw_record_clock_trace.md)

- [Corrected folder identities and conditional timestamp audit](UFA_Research/03_notes/part_37_fullpath_correction_and_clock_audit.md)

- [Superseded numeric-ID mapping; see Part 37 correction](UFA_Research/03_notes/part_36_fixedwing_source_associations.md)

- [Aircraft question selection and fixed-wing data feasibility](UFA_Research/03_notes/part_35_aircraft_question_and_data_feasibility.md)

- [What the project tests, aircraft relevance and contribution gate](UFA_Research/03_notes/part_34_scope_and_contribution_audit.md)

- [Official test checkpoint evaluation: coverage, cost and exclusions](UFA_Research/03_notes/part_33_official_checkpoint_evaluation.md)

- [Calibration allocation tradeoffs and development candidate](UFA_Research/03_notes/part_32_calibration_allocation_tradeoffs.md)

- [Interval undercoverage diagnostic and unresolved causes](UFA_Research/03_notes/part_31_interval_undercoverage_diagnostic.md)

- [Repeated engine-split robustness and remaining interval weakness](UFA_Research/03_notes/part_30_repeated_engine_split_robustness.md)
- [First fitted maintenance baselines and negative comparisons](UFA_Research/03_notes/part_29_first_fitted_maintenance_baselines.md)
- [Closest maintenance literature and frozen feasibility question](UFA_Research/03_notes/part_28_literature_and_frozen_feasibility_question.md)
- [Primary limitations and audited civil-maintenance data candidate](UFA_Research/03_notes/part_27_primary_limitations_and_candidate_data.md)
- [Aircraft chronology and document/data availability gate](UFA_Research/03_notes/part_26_aircraft_timeline_and_data_gate.md)
- [Current repair and frozen evidence](UFA_Research/03_notes/part_24_context_repair_and_evidence.md)
- [Aircraft source baseline and next physical-system questions](UFA_Research/03_notes/part_25_aircraft_source_baseline.md)
- [Earlier failed source-span experiment](UFA_Research/03_notes/part_22_span_evidence_falsification.md)
- [Aircraft relevance and remaining systems evidence](UFA_Research/03_notes/part_23_aircraft_relevance_and_research_tracks.md)
- [Extended primary-source review](UFA_Research/03_notes/part_21_extended_prior_art.md)
- [Current methods comparison and originality limits](UFA_Research/03_notes/part_18_closest_methods_review.md)
- [Recognizer-only baseline and claim audit](UFA_Research/03_notes/part_19_architecture_and_claim_audit.md)
- [Research extension before compilation](UFA_Research/00_admin/part_20_research_decision_protocol.md)
- [Research archive](UFA_Research/README.md)
- [Initial evidence map](UFA_Research/03_notes/part_01_evidence_map.md)
- [Four-document critical review](UFA_Research/03_notes/part_02_four_paper_review.md)
- [Initial feasibility assessment](UFA_Research/03_notes/part_03_feasibility_report.md)
- [Methods comparison and revised gap](UFA_Research/03_notes/part_04_methods_and_gap.md)
- [Draft evaluation protocol](UFA_Research/00_admin/evaluation_protocol_v0_1.md)
- [Semantic review and development pilot](UFA_Research/03_notes/part_05_semantic_review_and_pilot.md)
- [Development fixtures and task contract](UFA_Research/04_data/development_pilot_v0_1/README.md)
- [First measured development pilot](UFA_Research/03_notes/part_06_measured_development_pilot.md)
- [Separate JSON-only follow-up](UFA_Research/03_notes/part_07_json_output_condition.md)
- [Reference review and evaluation gate](UFA_Research/03_notes/part_08_reference_review_and_evaluation_gate.md)
- [Failure audit and bounded validator](UFA_Research/03_notes/part_09_failure_audit_and_validator.md)
- [Larger local-model feasibility screen](UFA_Research/03_notes/larger_model_candidate_v0_1.md)
- [Observed larger-model feasibility attempts](UFA_Research/03_notes/larger_model_feasibility_results.md)
- [Measured larger-model comparison](UFA_Research/03_notes/part_10_larger_model_comparison.md)
- [Validator blind spots from targeted probes](UFA_Research/03_notes/part_11_validator_blind_spots.md)
- [Originality screen and contribution gate](UFA_Research/03_notes/part_12_originality_screen_and_contribution_gate.md)
- [Validator v2 design gate](UFA_Research/00_admin/validator_v2_design_gate.md)
- [Versioned checker fixes and coverage regression](UFA_Research/03_notes/part_13_versioned_checker_and_coverage.md)
- [Compositional coverage recovery](UFA_Research/03_notes/part_14_compositional_coverage_recovery.md)
- [Explicit field-binding coverage](UFA_Research/03_notes/part_15_explicit_field_bindings.md)
- [Relational site constraints](UFA_Research/03_notes/part_16_relational_site_constraints.md)
- [Frozen finite-construction stress test](UFA_Research/03_notes/part_17_frozen_construction_stress.md)
- [Blank human-review packet](UFA_Research/04_data/reference_review_v0_1/README.md)
- [Experiment scripts and reproduction](UFA_Research/06_experiments/README.md)

I have constructed 36 development-only metadata examples in 12 source-case groups and measured a conventional parser and one local Qwen3-0.6B Q8 configuration. The parser matches all 36 provisional references. The model's strict responses all violate the JSON-only contract; a separately labelled outer-fence diagnostic matches 13 of 36 references. These are development results, not independently validated or held-out performance.

In a separate follow-up, enforcing JSON-object syntax yields 36/36 parseable JSON objects, 28/36 task-contract-valid responses and 13/36 full-reference matches. The same cases pass as in the earlier fence-removal diagnostic. This setting fixes the raw syntax obstacle in this pass without improving full-response reference agreement.

The approved Qwen3-4B-Instruct-2507 Q4_K_M configuration subsequently matches 35/36 provisional references, with 36/36 contract-valid responses and median local response time 29.702 seconds. It runs with weight repacking disabled after a separately retained memory-limited feasibility attempt. One explicit site-conflict case remains wrong. These configuration differences do not isolate a size effect; cases and labels remain development-only and provisional.

Targeted probes then expose weaknesses in the original validator: eight false agreements and eight false flags among 23 hand-authored candidates with provisional labels, plus six separately unlabelled boundary candidates. These are 29 candidates across 20 deliberately constructed development cases, not model error rates or unseen performance. The original implementation and prior results are retained unchanged.

A separately versioned recognizer fixes the targeted probe failures at the same observed 12/23 candidate releases, but its narrow grammar recognises only 11/36 original instructions. It withholds 24 of the 4B model's 35 correct responses. I preserve this coverage regression and both v2 development iterations; these results do not establish an overall method improvement or novelty.

Subsequent compositional and explicit-binding extensions recover coverage to 24/36 original inputs, retaining all 13 correct smaller-model responses and 24 of the 35 correct larger-model responses in the saved replay. Twelve original inputs still lie outside the grammar. These are repeated development evaluations, not new model scores or unseen robustness evidence.

The relational-site extension reaches 27/36 original inputs and interprets the known D006-V3 conflict, flagging the saved 4B error instead of abstaining. It retains 26 correct 4B outputs while nine remain withheld. The raw model score is unchanged; these repairs remain development-only.

The source-frozen v2.4 candidate also passes a finite construction stress run: 390 construction-labelled inputs agree, 120 boundary inputs remain unresolved, and 1,290 supplied wrong candidate mutations are flagged while 390 correct candidates are retained. These synthetic constructions and mutations reflect known grammar/failure types and common authorship. The result does not establish independent natural-language validation, population risk, a novel method or an LLM benefit.

## Evidence and reproduction

Context-v3 subsequently repairs the tested omission using complete, restricted role interpretation. It flags all 28 earlier wrong span-accepted candidates, matches 264 new construction-labelled inputs and withholds 216 declared boundary inputs while retaining earlier measured coverage. The result is a bounded engineering repair, not independent operator-language validation, an LLM benefit or aircraft capability. Unsupported requests generate a non-executing review artifact with no guessed values. Part 25 resumes the dated primary-source aircraft evidence track.

The pretrained local Qwen weights have not been trained or fine-tuned; parser/checker changes do not update them. Part 29 fits four small numerical civil-maintenance predictors under a frozen internal protocol. Neither sensor-containing arm beats the constant on that first 20-engine internal validation. Part 30 retains that result and fits 50 predictors across ten further predefined partitions; the combined arm beats both constants in 9/10 splits, while interval coverage still falls to 60% in one split. These are repeated known source units, not independent new engines. This is regression-model training, not Qwen training; no official test evaluation, novel method or aircraft capability is claimed.

An earlier batch tested a separate literal-source/arithmetic checker on frozen author-constructed cases and replayed saved model outputs. It accepted 28 wrong challenge candidates, so I rejected it as a semantic-verification solution. Those negative results and the aircraft systems evidence gaps are retained in Parts 21–23; no whole-aircraft capability or new method is established.

The architecture audit does not establish a novel method or an LLM benefit. On the 36 visible development instructions, recognizer-only interpretation supplies 27 reference-matching answers, versus 26 released by the checked 4B configuration. Because the agreement checker requires the recognizer's complete interpretation, it cannot extend released coverage beyond that recognizer. I retain this negative finding and defer compilation while investigating a more defensible research question. See the claim ledger and research protocol above.

I retain original papers, page-labelled extractions, source records, and file hashes under `UFA_Research`. Published numerical results remain attributed to their sources. Planning calculations are labelled as theoretical and include their generating scripts. I will add experimental graphs only when the underlying measurements exist.

Third-party papers and other materials retain their original authorship and licences. Repository inclusion does not relicense them. The project currently contains no real-flight validation, combat system, or evidence of operational readiness.
