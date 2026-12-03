# Novelty decision and revised contribution

3 December 2026. **NO-GO for presenting the current work as a novel method. Conditional GO for a bounded empirical sensitivity study. Novelty is not established.** Task 4 is complete as a decision; the research objective of a defensible novel contribution remains unmet.

## Reason for the decision

The reviewed primary methods already contain the general common-label AUC rank contrast and the basic paired AP quadratic expression. Our additional onset constraints are specific implementation features whose originality remains unresolved. The measured temporal-order increment is weak on the current corpus, and its AP increment has not been measured. Correct code and a different constraint do not by themselves establish a substantial method contribution.

This is a judgement about the strength of the current claim, not a proof that every onset-constrained extension has already been published or is useless. The two unread close sources further prevent positive literature clearance. Even resolving those access gaps would not, by itself, supply the missing usefulness or annotation evidence.

## Revised contribution

> I evaluate two frozen training-label policies on the same released UAV telemetry, using common-label AP and AUC bounds and all single-session deletions. Within the declared hypothetical onset bands, the positive full-cohort AP comparison reverses after removal of the dominant session for every permitted labeling. This identifies a conditional dependence on recording-group composition that boundary timing within this contract does not resolve.

This is an adaptive same-corpus sensitivity result. It does not establish the actual fault onset, a general model benefit, a causal explanation, a defective session, deployment performance, external replication or first-in-literature priority.

Working title: **Fault Onset and Recording Group Sensitivity in UAV Model Evaluation**. It describes an empirical study and carries no first-in-literature claim. The [research question](../00_admin/research_question_v1_0.md) remains compatible with this narrower contribution; its retrospective status and metric choices remain unchanged.

## Supported observations

U includes an explicitly unlabelled training recording assigned zero. W excludes it and reweights labelled negatives to match U's class mass. Both use the fixed common preprocessing and objective from the control study. The unknown recording supplies no evaluation truth; its assigned zero label is an assumption.

The following ranges use the same frozen scores and the declared hypothetical onset contract. Endpoints are rounded outward to four decimal places in percentage points; the complete rational values remain in the result records. These are deterministic ranges, not confidence intervals or physical onset guarantees.

| Comparison | Paired range in percentage points | Interpretation within this contract |
| --- | --- | --- |
| Full-cohort macro AP, U minus W | [+1.4888, +1.5757] | Every allowed labeling favors U on this metric and recorded cohort. |
| Macro AP after removing 2018-07-30-16 | [-0.6774, -0.6281] | Every allowed labeling favors W on the remaining eleven sessions. |
| Full-cohort macro AUC, U minus W | [-0.1770, -0.1520] | The AUC comparison favors W. |

All twelve one-session deletions were recorded. Each deletion changes only the evaluation aggregate; the existing held-out model fits and remaining scores stay fixed. Highlighting the dominant-session reversal describes a previously observed stress result; it is not a new held-out discovery and does not justify discarding that session. The AP and AUC comparisons summarize different ranking properties. Neither establishes deployment superiority.

Common-label pairing can be useful here: it identifies the macro AUC sign that the separate marginal outer range leaves unresolved. Both AP ranges already identify the same positive full-cohort sign. These observations support an application of an established evaluation principle; they do not establish our invention of that principle.

The additional temporal-order assumption reduces the AUC macro range width by 0.6484% beyond unordered pairing and adds zero session sign decisions. The earlier 32.6-fold comparison measures shared-label coupling because both marginal calculations already impose onset order. Constructed examples demonstrate capability, but cannot replace a justified empirical setting. The incremental AP effect of temporal order remains unknown.

## Claim decisions

| Claim | Decision | Reason |
| --- | --- | --- |
| N1: Evaluation under incomplete or temporally uncertain labels is a new general research idea. | Reject general originality | The reviewed incomplete-assessment, temporal-tolerance and imprecise-timestamp works already study these general concerns. |
| N2: A paired AUC rank-difference representation and common-label endpoints are our invention. | Reject as our invention | P54 Appendix D explicitly supplies paired midrank-difference completion bounds. Our count conditioning and onset restrictions do not establish originality of that foundation. |
| N3: The basic quadratic expression for paired AP is our invention. | Reject as our invention | P57 Section 3, Equation 2 already expresses paired AP using common binary label products. |
| N4: The ordered-onset AUC dynamic program is a sufficiently novel and useful main contribution. | Not established; do not promote | The constraint-specific implementation is checked, but its priority remains unresolved. The AUC ablation gives only 0.6484 percent additional width reduction and zero extra session sign decisions on this corpus. |
| N5: Exact ordered-onset AP enumeration establishes a new scalable method. | Not established; do not promote | Exact computation is supported; enumeration is exponential, basic paired AP algebra has precedent, temporal-order increment for AP is unmeasured, and no matched efficiency comparison establishes an advantage. |
| E1: Within the declared onset contract, timing ambiguity does not remove the observed group-deletion reversal in macro AP. | Supported conditionally; priority unassessed | The full-cohort paired AP range is positive; removing session 2018-07-30-16 yields an entirely negative range across all permitted labels. All twelve single-session deletions are retained. |
| E2: Model U is generally superior to model W. | Unsupported generalization | Session effects vary, the AP average reverses under one deletion, macro AUC favors W, and the cohort is not a defined deployment population. |
| E3: Our onset intervals have calibrated physical or population coverage. | Unsupported | The plus/minus 0.2 second band is a hypothetical sensitivity contract. Exact optimization cannot establish that the physical onset lies within it or supply sampling coverage. |
| S1: The present results demonstrate an integrated autonomous fighter aircraft or improved flight capability. | Outside the evidence scope | This work evaluates frozen fault-monitoring scores offline on public unarmed UAV data. No integrated aircraft or flight-control result is demonstrated. |

## Conditions still unmet

| Condition | Current status | Evidence gap |
| --- | --- | --- |
| Verified distinction from closest primary methods | not met | General formulations overlap; specific onset-priority comparison remains incomplete and two close sources are unread. |
| Evidence that the ambiguity contract describes the intended annotation process | not met | The timing width is hypothetical; outside-band label correctness and single-transition structure are assumed. |
| Useful incremental inference beyond compatible baselines | insufficient | AUC temporal ablation adds no real-session sign decisions; AP temporal increment is unmeasured. Narrower paired ranges alone do not establish the temporal component's value. |
| External predictive or empirical validation | not met | Current findings reuse inspected ALFA scores. External metadata review is not a predictive replication. |

## What continues and what would change the decision

I close promotion of the current method as a novel contribution on the present evidence. I retain the derivations, checked solvers, negative results and empirical sensitivity finding. No new detector training, stronger LLM or larger parameter search follows from this decision.

The next planned task is a bounded assessment of practical decision usefulness under compatible assumptions. It must keep separate the usefulness of established pairing, the extra contribution from temporal restrictions, and sensitivity to recording-group composition. Existing outcomes are development evidence. Any new outcomes need a written design specifying the distinct question, justified inputs, comparator, metric and decision rule before inspection.

The conditional empirical route must also pass the planned annotation-evidence and external-data feasibility checks. It is not an instruction to begin an external experiment now. If additional value or a defensible annotation basis is not supported, I will retain the work as a reproducible sensitivity report and close this contribution branch. A negative result can be informative without being an original discovery.

Reopening a novel-method claim requires both a verified methodological distinction and useful evidence under justified assumptions. A larger effect, another dataset, a renamed method or a resolved access barrier alone is insufficient. I will not widen onset bands after seeing outcomes, select a favorable subset or present constructed cases as independent aircraft evidence.

The comparison and this judgement do not establish external validity or publication readiness. The scope remains offline unarmed UAV fault-monitoring evaluation; the original integrated fighter-development ambition is not achieved by these calculations.

## Evidence and reproducibility

The [structured decision](../04_data/task_4_novelty_decision_v0_1/decision.json) records all nine claims, four gates and continuation conditions. The [method comparison](part_81_method_comparison.md) supplies the primary-source distinctions; the [full-text review](part_80_closest_methods_full_text_review.md) records reading scope and unresolved access. The [decision checks](../07_logs/part_82_decision_checks.json) verify source links, comparison provenance, exact reconstruction of the AP ranges, outward rounding and consistency with the frozen ablation. They do not prove originality or independently reproduce the published methods.

Evidence by claim:

- N1: [03_notes/part_80_closest_methods_full_text_review.md](../03_notes/part_80_closest_methods_full_text_review.md); [03_notes/part_81_method_comparison.md](../03_notes/part_81_method_comparison.md).
- N2: [04_data/method_comparison_v0_1/comparison.json](../04_data/method_comparison_v0_1/comparison.json); [03_notes/part_80_closest_methods_full_text_review.md](../03_notes/part_80_closest_methods_full_text_review.md).
- N3: [04_data/method_comparison_v0_1/comparison.json](../04_data/method_comparison_v0_1/comparison.json); [03_notes/part_80_closest_methods_full_text_review.md](../03_notes/part_80_closest_methods_full_text_review.md).
- N4: [06_experiments/results/onset_structure_ablation_v0_1/result.json](../06_experiments/results/onset_structure_ablation_v0_1/result.json); [03_notes/part_76_temporal_capability_and_contribution_decision.md](../03_notes/part_76_temporal_capability_and_contribution_decision.md); [03_notes/part_81_method_comparison.md](../03_notes/part_81_method_comparison.md).
- N5: [06_experiments/paired_onset_ap_bounds_v0_1.py](../06_experiments/paired_onset_ap_bounds_v0_1.py); [07_logs/part_78_ap_real_checks.json](../07_logs/part_78_ap_real_checks.json); [03_notes/part_81_method_comparison.md](../03_notes/part_81_method_comparison.md).
- E1: [06_experiments/results/paired_onset_ap_v0_1/result.json](../06_experiments/results/paired_onset_ap_v0_1/result.json); [06_experiments/results/paired_onset_ap_v0_1/group_deletion_sensitivity.json](../06_experiments/results/paired_onset_ap_v0_1/group_deletion_sensitivity.json); [07_logs/part_78_ap_real_checks.json](../07_logs/part_78_ap_real_checks.json).
- E2: [06_experiments/results/paired_onset_auc_bounds_v0_1/result.json](../06_experiments/results/paired_onset_auc_bounds_v0_1/result.json); [06_experiments/results/paired_onset_ap_v0_1/sessions.csv](../06_experiments/results/paired_onset_ap_v0_1/sessions.csv); [06_experiments/results/paired_onset_ap_v0_1/group_deletion_sensitivity.json](../06_experiments/results/paired_onset_ap_v0_1/group_deletion_sensitivity.json).
- E3: [00_admin/research_question_v1_0.md](../00_admin/research_question_v1_0.md); [00_admin/paired_onset_ap_protocol_v0_1.md](../00_admin/paired_onset_ap_protocol_v0_1.md); [00_admin/paired_onset_auc_protocol_v0_1.md](../00_admin/paired_onset_auc_protocol_v0_1.md).
- S1: [00_admin/research_question_v1_0.md](../00_admin/research_question_v1_0.md); [03_notes/part_79_ap_prior_art_and_decision.md](../03_notes/part_79_ap_prior_art_and_decision.md).

Automated assistance is recorded. No new experiment, model fit or independent human replication occurred in this decision task. Previous source records and experiment results remain unchanged.
