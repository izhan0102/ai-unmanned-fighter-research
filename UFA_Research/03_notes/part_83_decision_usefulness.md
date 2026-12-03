# Decision usefulness of the fixed score bounds

3 December 2026. Task 5 is complete as a conditional usefulness assessment. Shared-label pairing changes some model-comparison decisions on the inspected data. The additional temporal-order constraint has a much smaller demonstrated effect. Operational benefit remains unestablished because no justified minimum gain, false-alarm budget or detection deadline is supplied.

## Scope and decision rule

I replay the saved exact endpoints with unchanged scores, labels outside the bands and hypothetical +/-0.2 second onset bands. The replay covers all 12 sessions, the equal-session macro and all 12 one-session-deletion macros. These 25 views per metric are dependent summaries of one inspected corpus. Deletions alter only the evaluation aggregate and do not refit any model. The [protocol](../00_admin/decision_usefulness_protocol_v0_1.md) fixes this scope before the replay outputs are produced.

For a required improvement delta >= 0, a range [L,H] establishes that U exceeds W by more than delta only if L > delta, and W exceeds U only if -H > delta. The positive strict-margin frontier is max(0,L,-H). The frontier itself is excluded. Zero means there is no strict winner for every allowed labeling; it does not mean that the actual metric difference is zero. An exact tie is recorded separately.

I report the entire frontier rather than selecting a favorable effect threshold after inspecting results. This establishes which hypothetical margin decisions follow from the label contract. It does not supply a practical value for delta.

## Session decisions at zero margin

| Metric and calculation | U higher | W higher | Exact tie | Strict winner unidentified |
| --- | --- | --- | --- | --- |
| AUC separate ordered marginal outer | 2 | 2 | 0 | 8 |
| AUC unordered paired | 3 | 5 | 1 | 3 |
| AUC ordered paired | 3 | 5 | 1 | 3 |
| AP separate ordered marginal outer | 1 | 2 | 0 | 9 |
| AP ordered paired | 4 | 4 | 1 | 3 |

Pairing adds four strict session decisions for AUC and five for AP relative to separate marginal subtraction over the same ordered feasible set. The AUC unordered comparison already recovers all four additional strict decisions, so temporal ordering adds none at zero margin. Both paired calculations also establish an exact AUC tie that the marginal outer range does not identify. A tie is not counted as a newly established winner.

The AP comparison isolates common-label coupling because both AP calculations already impose onset order. It does not measure AP's incremental temporal-order contribution. No unordered AP computation is introduced here.

## Full cohort macro margin frontiers

Values below are approximate percentage-point displays. The saved exact rational endpoints control any strict threshold decision.

| Metric and calculation | Winner at zero margin | Strict-margin frontier in percentage points |
| --- | --- | --- |
| AUC marginal outer | Unidentified | 0 |
| AUC unordered paired | W | 0.1518710242 |
| AUC ordered paired | W | 0.1520296906 |
| AP marginal outer | U | 0.8856655028 |
| AP ordered paired | U | 1.4888133670 |

For example, a separately justified AP margin lying between the marginal and paired frontiers could be decided by the paired calculation while remaining unidentified by the outer range. No such operational margin is selected here. The extra AUC margin supplied by temporal ordering is about 0.0001587 percentage points. That is a real mathematical increment, whose practical relevance has not been shown.

The full-cohort AP comparison favors U and AUC favors W. The previously observed AP reversal after deleting the dominant session remains an evaluation-composition result. All session and deletion views are preserved in the outputs; they cannot be treated as independent trials of effectiveness.

## Verification and consequence

The reporting script produces 125 exact aggregate records and 75 compatible-bound comparisons. A separate direct aggregation implementation reconstructs every range from the source endpoints, checks containment and added decisions, and verifies that strict certification fails at each frontier endpoint. Both implementations use the same automated research process. They reuse the previous solver checks; they do not independently validate physical labels.

The results support a concrete use of established pairing: avoiding some unresolved or overly cautious model comparisons under a fixed label contract. They do not establish a new evaluation principle, general model superiority or flight benefit. Task 4's no-go for a novel-method headline remains unchanged. Task 6 must determine how the label contract relates to the annotation process before these decisions can receive a physical interpretation.

Evidence: [all records](../06_experiments/results/decision_usefulness_v0_1/records.json), [every compatible comparison](../06_experiments/results/decision_usefulness_v0_1/comparisons.json), [summary](../06_experiments/results/decision_usefulness_v0_1/result.json), [separate checks](../07_logs/part_83_usefulness_checks.json), and [figure](../05_figures/decision_usefulness_v0_1/decisions_and_frontiers.png). The figure was opened and checked; its initial overlapping legend and ambiguous axis units were corrected before delivery. No new model was fitted.
