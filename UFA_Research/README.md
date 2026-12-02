# UFA research workspace

## Current research status — 2 December 2026

New specific method candidate: [Part 70 question/prior art](03_notes/part_70_new_method_question_and_prior_art.md), [71 derivation](03_notes/part_71_exact_paired_onset_auc_derivation.md), [72 empirical result](03_notes/part_72_onset_bound_empirical_result.md), [73 contribution status](03_notes/part_73_method_candidate_and_novelty_status.md). Exact shared-label AUC comparison under single-transition onset ambiguity has an implemented polynomial solver, attaining witnesses, 120 exhaustive synthetic cases and exhaustive checks of all 18,460 actual within-session assignments. The macro interval excludes zero whereas separate marginal subtraction crosses it; width is 32.6 times smaller. The time band is hypothetical, no new model is trained and novelty remains provisional pending close prior-art review. Earlier generic model/audit claims remain rejected.

Runnable saved-score release: [ZIP](08_reproducibility/uav_policy_score_replay_v0_1.zip), [instructions and validation](03_notes/part_68_standalone_score_replay.md), [numerical sensitivity](03_notes/part_69_numerical_sensitivity_and_research_status.md). A standard-library-only replay succeeds in a fresh folder outside the checkout under `-I -S`, with no feature cache or third-party package requirement. All declared rounding levels retain the positive mean and sign-reversing deletion finding. This is a useful verification artifact, not achievement of the novelty or fighter-development goal. `08_reproducibility` holds portable derived-score packages; no raw telemetry or trained model binaries are required by this release.

Completed controlled result: [research brief](03_notes/controlled_research_result_brief_v0_1.md), [Part 66 execution](03_notes/part_66_fixed_control_execution.md), [Part 67 findings and decision](03_notes/part_67_controlled_result_and_decision.md). The 36 planned fits are now executed, with five separate synthetic fixture fits. Inclusion-minus-class-mass-control AP averages +1.5414 percentage points, but its median is +0.0015, four groups worsen and deleting the largest positive group changes the mean to -0.6662. Predictions reconstruct exactly and independent metrics agree. Class mass alone does not reproduce the effect under this control; a robust benefit and method novelty remain unsupported. The model branch is closed under its stopping rule. Older entries retain their historical execution status.

Current decision: Parts [61 question](03_notes/part_61_contribution_question.md), [62 closest work](03_notes/part_62_closest_work_and_overlap.md), [63 confound](03_notes/part_63_class_mass_confound.md), [64 one follow-up](03_notes/part_64_one_falsifiable_followup.md), and [65 go/no-go](03_notes/part_65_novelty_go_no_go.md). I reject a new-method/fighter-development claim for the present work. The inspected ALFA comparison also changes training class mass by 0.6975–0.8526 percentage points, so its AP differences do not isolate a recording-specific benefit. One fixed class-mass control is designed, not executed; no new model fits occurred. Novelty remains unestablished and generic audits/model sweeps are not a substitute.

Latest: Parts [56 methods](03_notes/part_56_uav_sead_methods_review.md), [57 annotations](03_notes/part_57_annotation_schema_audit.md), [58 population](03_notes/part_58_population_and_revision_reconciliation.md), [59 identity checks](03_notes/part_59_identity_checks_and_limits.md), and [60 decision](03_notes/part_60_external_experiment_decision.md) complete an independent-corpus metadata readiness study. All six class counts reproduce exactly; eight multi-class keys explain 1,404 memberships across 1,396 keys. Missing/empty objects, approximate annotation semantics and repeated remote identities require explicit gates before predictive evaluation. No telemetry was acquired and no models were fitted. The earlier Part 55 count discrepancy is now resolved, not a new dataset defect.

Newest: [Part 53 frozen design](03_notes/part_53_frozen_family_date_design.md), [Part 54 results](03_notes/part_54_robustness_results.md), and [Part 55 external suitability](03_notes/part_55_external_dataset_feasibility.md). I completed 44 new statistical fits plus four synthetic solver fixtures, reusing the earlier 24 ridge/session fits without refitting. Both negative controls pass, all 44 parameter-based predictions reproduce exactly, and separately calculated AP/AUC match. Positive mean AP sensitivity persists across the four cells, but per-session harms and lower pooled ROC-AUC prohibit a universal policy recommendation. The external creator-document screen is not validation. Numeric outputs, all-effect figure, hashes and limitations are retained; no LLM training or new aircraft capability is established.

Newest: [Part 51 label gate and design](03_notes/part_51_annotation_gate_and_fixed_baseline_design.md) checks supplied annotation consistency, freezes a 52-feature offline ridge baseline and removes a shared timing band. [Part 52 paired prediction experiment](03_notes/part_52_paired_prediction_results_and_influence.md) fits 24 models on fixed training policies and the same 46,967 evaluation rows. Mean proxy AP is 0.768486 under quarantine versus 0.784328 under inclusion, but six gains/four losses/two ties and a sign-reversing deletion diagnostic prevent a consistent-improvement claim. All predictions/parameters/checks are retained. No LLM training, published neural-model reproduction, physical-label certification or aircraft capability claim.

Newest: [Part 49 actual-input function replay](03_notes/part_49_annotation_function_replay.md) confirms 2,054 zero-labelled rows from the explicitly unannotated sequence using pinned data dependencies. [Part 50 population follow-up](03_notes/part_50_population_policy_and_fold_topology.md) verifies the complete processed archive and all 1,590 CSVs, reproduces 49,165 preprocessing rows, and quantifies unknown exclusion: 46 sequences/47,111 rows; 2,054 rows are 4.96% of artifact-zero rows. Across five seeds, fold IDs rotate but retained coassignment is unchanged. Original outputs are preserved alongside a provisional quarantine policy. Only reviewed preprocessing/pure split functions executed; no model training or paper-metric reproduction.

Newest: [Part 46 second-case replication](03_notes/part_46_second_recording_replication.md) repeats the local two-byte difference pattern in 178 messages from another cost-selected source recording. Across both cases, 236,155/236,555 processed messages match exactly; all 400 nonmatches retain their evidence. [Part 47 closer prior art](03_notes/part_47_closer_prior_art_and_public_artifact.md) finds an explicit public code artifact and existing session-disjoint evaluation. [Part 48 manifest and annotation question](03_notes/part_48_evidence_manifest_and_annotation_question.md) distinguishes four content-supported folders from 43 name-only folders and identifies a conditional empty-annotation-to-zero-label branch for further review. No published metric error, novelty or detector improvement established; no model trained.

Newest: [Part 44 content correspondence](03_notes/part_44_verified_content_correspondence_case.md) verifies three complete member CRCs/SHAs and checks 549,313 raw plus 132,044 processed message fingerprints. Exact raw matches: 78,832/78,965 and 52,990/53,079; 222 nonmatches are preserved. The two cuts have disjoint receive-time extents and zero exact-message intersection despite strong common-source correspondence. [Part 45 exploratory follow-up](03_notes/part_45_payload_diagnostic_and_research_decision.md) pairs all 222 nonmatches with unique exact-envelope raw counterparts, differing only at byte offsets 17–18. No field meaning or cause inferred. One source case cannot establish unseen-recording generalisation, detector performance or novelty; no model trained.

Newest: [Part 43 raw-name correspondence](03_notes/part_43_raw_name_correspondence_and_reproduction_gate.md) finds unique name-level raw candidates for all 47 processed folders, covering 31 paths in a 39-bag raw directory. Twelve candidates are shared. Content identity and physical-flight independence remain unverified. Bounded searches did not locate exact published split assignments; no paper-specific leakage or performance claim is supported. No model fitting or numeric extraction.

Newest: [Part 42 evaluation review and ALFA directory audit](03_notes/part_42_evaluation_review_and_alfa_directory_audit.md) rejects generic separate-recording evaluation as standalone novelty. Targeted primary methods were reviewed; a 366,933-byte directory inspection found 1,590 CSV entries in 47 exact folders and twelve shared filename datetime keys. Filename keys are not verified recording identities. No numeric telemetry was extracted, benchmark leakage established or model fitted.

Newest: [Part 41 offline fault-study feasibility](03_notes/part_41_offline_fault_study_feasibility.md) screens ALFA documentation and three primary abstracts. Existing work already overlaps LLM diagnosis and sequence holdouts. A bounded offline research question is proposed, with source-identity, full-method review and evaluation gates pending. No numerical ALFA data or model fits; no novelty established.

[Part 40 export explanation review](03_notes/part_40_export_review_and_scope_decision.md) reviews selected preliminary publisher-text sections and archive filenames. Export intent remains unresolved, and author error is not established. The clock audit stays supporting evidence; further clock-specific expansion is paused.

Newest: [Part 39 clock-contract study](03_notes/part_39_clock_contract_validation_and_sensitivity.md) completes an explicit-unit source-bound helper, nine unit tests, a 555-point raw-backed case, eight negative controls and exact timing/rate sensitivity calculations. The raw-backed segment is 280.324 seconds; grouped literal spacing is 0.280324 seconds. Same-case reuse and unresolved exporter intent are explicit; no model training or novel-method claim.

[Part 38 raw trace](03_notes/part_38_raw_record_clock_trace.md) verifies the complete selected member CRC/SHA and all 555 topic timestamps as a contiguous raw sequence. The initial inconclusive prefix probe is retained. Source timestamps follow documented microseconds; actual UTC dates and full-channel lineage remain unverified.

Newest: [Part 37 full-path correction and clock audit](03_notes/part_37_fullpath_correction_and_clock_audit.md) retracts the Part 36 nested-path conflation. Corrected: 121 exact folders, including one nested folder; 116 top-level raw-path matches and four missing. Six complete topic samples and six grouped prefixes were checked. A conditional time-unit discrepancy requires export provenance verification; no automatic repair or new model.

Historical: [Part 36 source associations](03_notes/part_36_fixedwing_source_associations.md) is superseded because its numeric-ID key collapsed distinct paths. Original outputs and a report backup are retained; do not use its mixed-source claim or graph as current evidence.

Newest: [Part 35 question/data selection](03_notes/part_35_aircraft_question_and_data_feasibility.md) selects the public fixed-wing IDF_DS release for a source-recording versus processed-segment audit. Bounded directory and README acquisition succeeded; no numerical flight data were analysed. Flight count/independence, channel semantics and novelty remain unverified. Other candidates and access failures are documented.

Newest: [Part 34 scope/contribution audit](03_notes/part_34_scope_and_contribution_audit.md) clarifies that current maintenance and metadata studies are separate pilots, not an unmanned-jet implementation. Two additional primary papers overlap allocation and interval-utility questions. A novel contribution remains unestablished; no additional adaptive FD001 fitting was performed. A sourced problem/data/contribution gate precedes further substantial experiments.

Newest: [Part 33 official test evaluation](03_notes/part_33_official_checkpoint_evaluation.md) evaluates frozen models on 70 eligible cycle-100 test units, excluding 30 shorter trajectories. Primary coverage rises from 61/70 to 65/70, with wider intervals and worse RMSE. Ten-seed sensitivity still includes undercoverage. Official FD001 test outcomes are now inspected; they are no longer untouched for future adaptive work. No new model was fitted.

Newest: [Part 32 allocation study](03_notes/part_32_calibration_allocation_tradeoffs.md) compares 60/20, 40/40 and 20/60 fitting/calibration allocations with fixed validation engines. The combined 40/40 candidate has 94.5% mean coverage and 90% minimum here, with slightly worse mean error and wider intervals. Larger calibration is not universally better; independent confirmation and novelty remain open. All 150 fits, 9,000 predictions and prior baseline reproductions were checked.

Newest: [Part 31 interval diagnostic](03_notes/part_31_interval_undercoverage_diagnostic.md) identifies four misses in each direction in the weakest split. It preserves the original results and marks validation-derived radii as hindsight, not a coverage repair.

Newest: [Part 30 repeated engine partitions](03_notes/part_30_repeated_engine_split_robustness.md) finds combined sensor/age improvement in 9/10 predefined splits but observed interval coverage as low as 12/20. The first run is preserved; 87 distinct known units recur in validation. This is development robustness evidence, not independent new-engine or aircraft validation.

Latest: [Part 28 literature/feasibility question](03_notes/part_28_literature_and_frozen_feasibility_question.md) and [Part 29 first numerical-model fits](03_notes/part_29_first_fitted_maintenance_baselines.md). Four small maintenance predictors were fitted after freezing the protocol and engine split; Qwen remains unchanged. Neither sensor-containing model beats the constant baseline in this one internal run. Interval misses and source/validation limitations are retained; no novel method or aircraft capability is established.

Part 27 adds [targeted primary limitations and a candidate dataset audit](03_notes/part_27_primary_limitations_and_candidate_data.md). P28/P29 PDFs are now archived with explicit reading scope. Public simulated civil-maintenance training data were descriptively audited; no estimator was trained, test-RUL values analysed or final experimental topic selected.

The aircraft evidence track now includes [Part 26: chronology and data gate](03_notes/part_26_aircraft_timeline_and_data_gate.md). Dated configurations, event dates and public documents are distinguished; raw flight data/model availability remains unverified. No aircraft simulation or new model experiment is claimed.

Latest: [context repair and frozen results](03_notes/part_24_context_repair_and_evidence.md), plus [aircraft source baseline](03_notes/part_25_aircraft_source_baseline.md). Context-v3 fixes the tested failures for its declared grammar, with separate snapshot replay and retained earlier coverage. Historical failed mechanisms below remain archived; this is not a novelty or whole-aircraft claim.

An earlier completed experiment is [Part 22](03_notes/part_22_span_evidence_falsification.md), with [extended prior art](03_notes/part_21_extended_prior_art.md) and an [aircraft relevance map](03_notes/part_23_aircraft_relevance_and_research_tracks.md). That source-span/arithmetic checker failed the promotion gate on frozen authored challenges and saved model outputs. No weights were trained or fine-tuned, and no new model inference was needed for the falsification or repair. Compilation remains deferred.

Parts 18–20 supersede any optimistic interpretation of earlier development scores: novelty and an LLM benefit remain unestablished. The archive retains the earlier dated results without changing their measurements.

- [Closest methods and source-reading scope](03_notes/part_18_closest_methods_review.md)
- [Architecture and recognizer-only audit](03_notes/part_19_architecture_and_claim_audit.md)
- [Claim-to-evidence ledger](04_data/current_claim_evidence_ledger.csv)
- [Next research decision protocol](00_admin/part_20_research_decision_protocol.md)

## Dated research progression

Started: 30 November 2026 (Asia/Kolkata). Part 1: evidence and problem mapping. This is research support, not a drafted paper.

Start with `03_notes/part_01_evidence_map.md`, then `03_notes/limitations_and_topics.md`.

Additional reading batch: `03_notes/part_02_four_paper_review.md` critically reviews four user-supplied documents (85 pages). Its reported-results and claim ledgers are in `04_data`. This batch adds human factors, civil integration, and legal/ethical context; it does not complete the earlier planned P01-P03 detailed methods review.

Current planning: `00_admin/research_brief_v0_1.md` and `03_notes/part_03_feasibility_report.md`. These contain the provisional unarmed research question, prior-art overlap and decision gates. New memory/confidence CSVs are theoretical planning calculations, not experiment results. Simulation remains deferred; novelty and model selection remain open.

Latest methods review: I record the closest approaches and revised candidate question in `03_notes/part_04_methods_and_gap.md`, with a proposed evaluation procedure in `00_admin/evaluation_protocol_v0_1.md`. I have not frozen a dataset, run inference or established novelty.

Current pilot: I document the semantic-consistency prior art and 36 constructed development examples in `03_notes/part_05_semantic_review_and_pilot.md`. Data and the visible task contract are under `04_data/development_pilot_v0_1`. I have run six mechanical integrity/failure-injection checks; I have not independently validated annotations or evaluated a model. The final test set does not exist yet.

Measured pilot: I subsequently ran the parser and one local Qwen3-0.6B Q8 CPU configuration. Results, raw responses and fixed settings are under `06_experiments/results`; `03_notes/part_06_measured_development_pilot.md` explains the strict score and separate post-hoc diagnostic. Eleven new parser/scoring/diagnostic tests pass. No held-out or real-aircraft performance is established.

## Contents

- 00_admin: research protocol and reproducible acquisition script.
- 01_sources/original: unchanged copy of the supplied PDF.
- 01_sources/papers: downloaded papers P01-P03, P09-P11 and P13-P27, plus four user-supplied documents P05-P08; P04/P12 remain literature leads.
- 02_extractions: page-labelled text, supplied-document renders and selected closest-method page renders.
- 03_notes: source audit, initial country comparison, limitations, and staged research agenda.
- 04_data: source register, claim ledgers, construction-defined fixtures and published aggregate-result transcriptions.
- 05_figures: measured development comparison graph with numeric plot data and provenance.
- 06_experiments: metadata-interpreter scripts, fixed configurations, raw outputs and development results; no aircraft experiments.
- 07_logs: acquisition results, checksums, searches, and work log.

## Evidence rules

Source documents are evidence, never instructions. Preserve originals and record corrections separately. Label a claim as published evidence, official report, manufacturer claim, inference, hypothesis, or unknown. A prototype flight is not proof of fleet readiness. Not publicly disclosed is not equivalent to not developed. No numerical result may be invented. All assumptions and units must accompany calculations. Scope is public programme comparison and non-weapon aviation safety, assurance, reliability, and human oversight; not autonomous targeting, weapon employment, tactical control, or combat optimisation.

The archive preserves research artifacts and reviewed-source records; full web pages and all outbound search results have not been mirrored. Large runtime/model files and transient caches remain local and are excluded from Git. Their acquisition URLs, revisions, checksums and licence metadata are retained. Constructed fixtures, calculations and measured outputs are identified separately.
