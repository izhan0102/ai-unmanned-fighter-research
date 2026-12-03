# Research question for UAV fault monitoring evaluation

Version 1.0, 3 December 2026. This specification fixes the question and claim boundaries for the next phase. It is written after the ALFA results in Parts 61–79 were inspected. It is a retrospective study definition, not preregistration of those results. Earlier protocols retain their original dates, metric priorities and interpretation history.

## The question

**For two fixed fault-monitoring models evaluated on the same UAV telemetry, which conclusions about their relative ranking performance hold for every label assignment allowed by an explicit fault-onset uncertainty model, and do those conclusions persist when the recorded-group composition changes?**

In plain language: if I do not know the exact moment a fault began, would the same model still appear better? If the average favors one model, does that conclusion depend on a particular recording group?

I study the evaluation of fault-monitoring models. A positive result would make a model comparison more defensible under stated annotation assumptions. It would not itself make an aircraft detect faults better. The current study concerns offline public unarmed UAV data; it does not establish a fighter design or integrated flight system.

Working title: **Comparing UAV Fault Monitoring Models Under Uncertain Fault Onsets**. This descriptive title makes no claim of a new algorithm or established novelty.

## The problem and proposed answer

A benchmark normally assigns one binary fault label to each telemetry row. If the onset annotation is uncertain, several label vectors may be consistent with an assumed timing interval. A comparison based only on the released labels does not describe all those possibilities. Optimizing each model against a different label vector can also give a difference that no common labeling actually attains.

I therefore compare both models against the same feasible label vector and calculate the smallest and largest performance differences over the entire declared set. I then distinguish sensitivity to onset labels from sensitivity to the collection of recorded groups. These are separate questions: a narrow onset range can coexist with a reversal after one group is removed.

The candidate contribution is a reproducible analysis of these conditional comparisons and their practical consequences. Whether its method or empirical findings add something to the closest published work remains an open question for the literature comparison. Exact enumeration, standard metrics, shared labels and existing optimization techniques are not assumed to be inventions.

## Quantities being compared

| Element | Definition for the current case study |
| --- | --- |
| Prediction task | Rank telemetry rows by a fixed model score for the released binary fault-label task. Scores need not be probabilities. |
| Models | Frozen U and W ridge models from the class-mass control study. U includes an explicitly unlabelled training recording assigned zero; W excludes it and reweights labelled negatives to match U's training class mass. Both use the same labelled-training preprocessing and fixed objective. The assigned zeros are an assumption, not verified health labels. |
| Evaluation population | The existing 47,111 rows in 46 sequences after excluding 2,054 explicitly unknown-label rows, retaining 144 ambiguous boundary rows. The unknown recording used in U's training never supplies evaluation truth. |
| Comparison unit | Each of the original 12 filename-session holdouts. Each row has both models' scores from the relevant held-out fit. Filename grouping is a proxy and does not establish independent physical events. |
| Aggregation | Equal weight for each session's metric difference. This estimates a descriptive macro comparison for these recorded groups, not performance for a deployment population. Rows and sessions are not interchangeable sample sizes. |
| Main reporting metric for the next phase | Non-interpolated average precision, AP, with tied scores evaluated together as blocks. This is a reporting choice made after inspecting existing AP and AUC results, not an outcome-blind selection. |
| Companion metric | ROC-AUC, reported alongside AP, including disagreement in signs. The earlier AUC protocol's primary status remains part of its historical record. |

AP summarizes precision along the score ranking as fault-labelled rows are recovered. ROC-AUC summarizes positive-versus-negative ordering. Neither metric, by itself, measures a safe detection deadline, false alarms per flight hour, calibrated fault probability or online detection latency. Those would require separately justified tasks and evidence.

## Label uncertainty and its limits

For the current development case I retain the existing 36 time-ordered, disjoint four-row bands around source onsets. Each permits a zero prefix followed by a positive suffix, including all-zero and all-positive choices. Labels outside the bands remain fixed. Both models always receive the same complete label vector.

The bands use the existing hypothetical +/-0.2 second sensitivity rule. They are not measured onset confidence intervals and are not asserted to contain the physical fault onset. The model assumes one zero-to-one transition within each band. It does not cover arbitrary annotation errors, fault recovery, multiple transitions within a band or erroneous fixed labels outside it. Separate bands may vary freely under this mathematical contract; this is not a claim of statistical or physical independence. No result-dependent widening or narrowing is part of this specification.

A later dataset or evidence-based timing contract requires a separate versioned design before its outcomes are examined. If the available annotations cannot justify this transition structure, I must revise the contract or decline the comparison rather than silently transfer it.

## Exact target of the calculation

Let `Y_g` be the allowed label vectors for session `g`, and let `s_Ug` and `s_Wg` be its fixed scores. For metric `M`, define

`Delta_g(y) = M(s_Ug, y) - M(s_Wg, y)`.

The target is the range with attained endpoints

`L_g = min over y in Y_g of Delta_g(y)` and `H_g = max over y in Y_g of Delta_g(y)`.

Both terms use the same `y`. With freely varying session label sets and fixed equal session weights, the macro endpoints are `L = sum_g L_g / G` and `H = sum_g H_g / G`. A changed contract that links session onsets requires a joint calculation; summing separate extrema would no longer automatically give sharp endpoints.

I interpret the interval as follows:

- `L > 0`: U ranks higher under every allowed labeling for this metric and cohort.
- `H < 0`: W ranks higher under every allowed labeling.
- `L = H = 0`: the metric differences are exactly tied throughout the allowed set.
- Otherwise: there is no strict winner for every labeling. An interval crossing zero permits opposite signs; one merely touching zero permits a tie and must not be described as a proven reversal.

The feasible metric differences form a finite set; points between its minimum and maximum need not all be attainable. These are deterministic ranges conditional on labels, scores and constraints. They are not population confidence intervals. Exact rational endpoints determine the signs; a numerical verification tolerance is not a practical benefit threshold. No minimum practically useful improvement has yet been justified, so sign identification alone will not establish operational value.

AP requires positive labels; ROC-AUC requires both classes. A contract containing metric-undefined assignments must be rejected or explicitly reformulated before calculating an unconditional range. Such assignments must not be dropped silently.

## Questions and evidence required

| Question | Evidence that answers it | Finding that limits the claim |
| --- | --- | --- |
| Is the model-comparison sign identified under onset uncertainty? | Attained minimum and maximum paired differences, with witnesses and independent metric checks. | A range including zero does not identify a strict winner. A nonzero range applies only within its label contract. |
| Does sharing labels improve the inference compared with separate model extrema? | Compare the sharp paired range with the outer interval formed by subtracting separate marginal ranges over the same feasible set. Record whether the conclusion changes, as well as the width. | A narrower range with the same decision may have little additional decision value. |
| Does temporal order add value beyond sharing labels? | Compare ordered and unordered paired ranges while keeping rows, scores and ambiguous-row locations fixed, using exact checks where feasible. | The previous AUC ablation adds only 0.6484% width reduction and no session sign decisions. That result cannot be advertised as a large temporal advantage. AP's incremental temporal effect is not yet established. |
| Is an identified macro comparison stable to group composition? | Report all session ranges and every single-session deletion; preserve equal weighting of the remaining sessions. | A reversal shows dependence on the recorded cohort. Deletion is a stress analysis, not proof that the omitted group is invalid or that a deployment population favors the other model. |
| Is the contribution distinct and useful beyond this development case? | A precise comparison with closest primary methods, justified annotation semantics and a separately designed external study. | Existing equivalent methods or no useful additional decisions can defeat a novelty or usefulness claim, even if the implementation is correct. |

Here, the composition stress analysis means removing one recorded session at a time. Passing every such deletion would not establish robustness to arbitrary mixtures, multiple deletions or new flight populations.

The mathematical question is answered only when the computation is correct, extrema are attainable and undefined cases are handled. The practical question additionally requires justified uncertainty assumptions and a consequence beyond interval tightening. A novel-method claim additionally requires a defensible distinction from the literature. These conditions must not be substituted for one another.

## What is already known

The current AP range favors U on the full recorded cohort, but removing the dominant session yields a negative range for every allowed onset assignment. Thus, within the declared timing contract, onset ambiguity does not explain away that group-deletion reversal. The full-cohort macro AUC range favors W. These are already observed development findings; future designs must not present them as new predictions.

The existing checks validate calculations on fixed scores. The processed feature pipeline is retrospective, and the study does not establish causal online monitoring. No stronger model, new training run or simulator is needed to finish defining this question. Choosing future models, datasets, timing widths and practical decision thresholds belongs to later evidence-driven designs.

## Scope and completion of this task

This task fixes the question, comparison, uncertainty assumptions, decision rules and evidence requirements. It is complete as a study specification. It does not complete the literature review, establish novelty, calibrate onset uncertainty or authorize claims of general aircraft performance. Negative or equivalent-to-prior-work outcomes remain valid answers; they must not trigger unconstrained model searches intended to manufacture a discovery.

Any material change to the question, primary reporting metric, cohort, band rule or group weights requires a dated revision with a reason and a statement of which outcomes were already inspected. Earlier versions and experimental outputs remain available.

## Supporting repository records

- [Earlier contribution question](../03_notes/part_61_contribution_question.md) and [fixed U and W training design](alfa_class_mass_control_protocol_v0_1.md).
- [AUC onset protocol](paired_onset_auc_protocol_v0_1.md), [AUC result data](../06_experiments/results/paired_onset_auc_bounds_v0_1/result.json) and [temporal ablation](../03_notes/part_74_temporal_structure_ablation.md).
- [AP derivation](../03_notes/part_77_exact_paired_ap_derivation.md), [AP findings](../03_notes/part_78_paired_ap_results.md), [all group-deletion ranges](../06_experiments/results/paired_onset_ap_v0_1/group_deletion_sensitivity.json) and [contribution decision](../03_notes/part_79_ap_prior_art_and_decision.md).
- [Small-case AP checks](../07_logs/part_77_ap_fixture_checks.json) and [real-data AP checks](../07_logs/part_78_ap_real_checks.json). These use distinct implementations in the same automated research process, not independent personnel. Automated assistance and source provenance remain recorded in the research logs.
