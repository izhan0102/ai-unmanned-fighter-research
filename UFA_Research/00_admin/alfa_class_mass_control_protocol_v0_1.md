# Proposed class-mass control: one bounded follow-up

2 December 2026. **Design only; no new fits executed.** Earlier ALFA outcomes and this dataset have already been inspected. This would be an adaptive same-corpus diagnostic, not external confirmation, a preregistered discovery or a new algorithm.

## Question and falsifiable interpretation

Does including this particular unlabelled sequence under an assumed-zero label change held-out ranking beyond a control that matches the resulting negative/positive training mass? A claimed recording-specific favourable effect is weakened if the class-mass control matches or exceeds inclusion, if the paired direction varies materially across sessions, or if deleting one session reverses the mean sign. Failure to outperform does not make the unknown sequence healthy and does not show quarantine is universally optimal.

This comparison concerns a fixed dataset and training objective. A difference would reflect the unknown sequence's feature/label contribution relative to the defined reweighting control, not the causal effect of real aircraft health or a uniquely isolated mechanism. It cannot distinguish every possible feature-distribution effect.

## Fixed cohort and three arms

Reuse the hashed 52-feature cache, fixed boundary mask, 46,967 labelled evaluation rows and 12 filename-session holdouts. The unknown sequence has 2,054 rows and never enters evaluation. Preserve whole candidate-source groups. Filenames remain proxies, not verified physical independence. Do not add models, hyperparameter sweeps, LLMs or new source acquisitions to this diagnostic.

For a holdout let labelled training contain n0 source-zero and n1 source-positive rows, n=n0+n1, and let m=2,054. Fit preprocessing on the quarantined labelled training only and freeze the resulting medians, means and scales across all three arms. This deliberate design change means the earlier fitted models cannot be reused as new-arm results.

- Q: labelled training only, unit weights.
- U: identical labelled training plus the unknown recording assigned zero, all unit weights.
- W: labelled training only; source-positive weights one, source-zero weights (n0+m)/n0. No new examples and no pseudo-label inference.

W has exactly n+m total weight and n1 positive weight, matching U's class mass and weighted prevalence. It does not match U's feature distribution. Matching class mass is an ordinary statistical control, not a claimed invention. A weighted effective sample size is not a count of independent new observations.

Use only fixed ridge, lambda=1, with objective sum_i w_i(y_i-a-z_i beta)^2/(2 sum_i w_i) + ||beta||^2/2 and an unpenalised intercept. Solve the augmented 53-dimensional normal equations with a zero intercept penalty. All three arms use this same solver, objective scaling and frozen preprocessing. Planned fits: 12 holdouts times 3 arms = 36, plus separately counted tiny solver fixtures. Preserve any solver failure; no silent revision or result-dependent stopping.

## Reporting and failure checks

Primary comparison is per-original-session AP(U)-AP(W); report all 12, their unweighted mean/median, positive/negative/tied counts at 1e-12 and leave-one-session mean range. AP(U)-AP(Q) and AP(W)-AP(Q), per-session AUC and pooled ranking are secondary. Do not interpret a positive sample mean alone as robust superiority. No p-values or population confidence intervals from unverified independent session proxies, test-chosen thresholds or accuracy claims.

Before any real fit: freeze code/input/protocol hashes and check weighted intercept-only arithmetic, unit-weight equivalence and invariance to multiplying all observation weights by a common positive constant. During evaluation require identical rows, disjoint group memberships and no test-derived preprocessing. Afterwards independently reconstruct parameters/predictions, objective residuals and ranking metrics without refitting. Save class weights and input row hashes.

Stop after this single diagnostic and interpret the result against the narrowed claim. Neither a positive nor negative result establishes priority. If there is no identifiable empirical contribution beyond existing work, retain the result as a reproduction exercise and do not keep adding audit batches or stronger models to imply novelty.
