# Paired AUC bounds under bounded onset ambiguity: candidate study

2 December 2026. This is a new evaluation-method candidate, not a new aircraft detector. Prior ALFA data/model outcomes are inspected. This protocol precedes computing boundary-row predictions or exact bound outcomes. No model will be fitted or tuned.

## Precise question

For two frozen score vectors on the same rows, can I compute sharp minimum/maximum ROC-AUC differences over every binary label assignment consistent with a bounded, single-transition onset in each released sequence? Both scorers must face the same label assignment. Optimising their marginal AUCs independently is an outer interval, not necessarily an attainable difference.

General rank-based AUC identities, dynamic programming, incomplete-label evaluation and sharp AUC bounds are existing ideas. Closely related aggregate-label research was found in the search; source access and mathematical distinctions must be documented. Novelty is a hypothesis requiring further prior-art review, never inferred from a successful implementation.

## Declared feasible set

Reuse frozen U and W models from the class-mass study. Evaluate all 47,111 rows of the 46 non-explicitly-unknown sequences, including the previously excluded 144 boundary rows. The 2,054 no-ground-truth rows stay excluded. This is an adaptive retrospective diagnostic, not external confirmation.

Use the existing symmetric 0.2-second boundary mask as a **hypothetical sensitivity contract**, not an empirically calibrated uncertainty interval. It must not be described as a physical guarantee or as the dataset's documented one-sided annotation delay. Outside the band, retain source labels. Within each sequence's time-ordered band, allow every prefix of zeros followed by a suffix of ones, including all zeros/all ones. Separate sequence bands vary independently under this contract; shared physical-event identities are not established. Confirm source labels are feasible and uncertain indices are disjoint and ordered.

Primary output: sharp per-session AUC(U)-AUC(W) intervals and their exact unweighted macro interval across the original 12 filename-session units. Scores are compared within each session from the same held-out training fits. Filename grouping is not certified physical independence. No pooled cross-fit ranking is primary.

## Method and validation

Use ascending average ranks with ties, doubled to integers. For a common label vector with P positives, the paired AUC numerator is linear: sum y_i(r2_U_i-r2_W_i); divide by 2P(N-P). Condition dynamic programming on the number of uncertain positives, combine allowed suffix choices, then minimise/maximise across feasible counts. Retain attaining label witnesses. If feasible labels can have P=0 or N, refuse an unconditional AUC certificate rather than silently remove those cases.

Before real boundary predictions, compare the solver with exact brute-force pairwise AUC on small synthetic cases, including ties and variable positive counts. Use a deterministic seeded schedule; retain every failure. Hand derivation and code checks do not establish novelty.

For real outputs independently check endpoint witnesses and metadata membership, reference-label inclusion, paired interval containment in independent marginal subtraction bounds and consistency with naive all-earliest/all-latest corners. Save every session even if no sign can be certified. Report ambiguity intervals as deterministic identification sets under the contract, not confidence intervals or actual flight-performance guarantees. Stop rather than convert unsupported assumptions into claims.
