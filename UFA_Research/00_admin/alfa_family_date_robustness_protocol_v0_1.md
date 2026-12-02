# Frozen model-family and date-key robustness study

Date: 2 December 2026. Saved before fitting the new robustness models. The Part 52 ridge/session outcomes are already inspected. This is same-corpus development robustness, not an untouched or external confirmation.

## Five-step scope

1. Freeze this design, input/reference hashes and solver checks before new predictive outcomes.
2. Fit one fixed logistic baseline under the existing session-proxy holdout rule.
3. Evaluate unchanged ridge and fixed logistic under whole filename-derived date-key holdout, including the identical-input negative control below.
4. Independently reconstruct all new predictions, metrics, grouping guards, optimisation checks and influence summaries.
5. Audit primary metadata/documentation for an external dataset, record remaining confirmation/contribution gates, document all findings and push the research artifacts.

## Fixed inputs and factorial comparisons

Reuse the hash-bound 52-feature cache, source labels, 144-row timing exclusion and 46,967 labelled evaluation rows. Keep unknown truth unresolved and never evaluate the unknown as normal/fault. Preserve the existing Part 52 ridge/session results as a frozen reference; do not refit them.

Run three new blocks: logistic/session (12 held-out keys × 2 policies = 24 fits), ridge/date (5 date keys × 2 = 10), and logistic/date (5 × 2 = 10). Total planned new fits: 44. Model families and parameters will not be selected using these outcomes.

The quarantine arm uses only other labelled groups. The inclusion arm adds the original 2,054 assumed-zero unknown rows **only when the unknown's corresponding grouping key is not held out**. For date-key holdout, its own date is excluded from training in both arms. Check zero train/evaluation key and raw-name-candidate overlap. Keys derive from filenames; they do not certify calendar truth, independent physical flights or vehicles.

## Common aggregation and controls

Primary for each model/split block: mean of the 12 within-session-proxy paired AP differences, inclusion minus quarantine. Under date holdout, score every held-out date's rows, then calculate AP separately for the same original session proxies. This preserves evaluation population and weighting while changing the training holdout rule. Report macro AP by date only as a separately labelled secondary summary.

Keep all per-proxy AP/AUROC effects, pooled secondary metrics and descriptive leave-one-proxy mean ranges. No confidence interval, significance, calibrated-probability, alarm, operational detector or superiority claim. No-positive AP and one-class AUROC stay explicitly undefined. Reused data and observed outcomes are not independent new experiments.

Negative control: for date holdout of the unknown input's own date, both policy training-row sets must be identical. Fit both arms independently and require logits/scores to agree within 1e-12; record their shared membership and prediction difference. This is an implementation/split control, not extra scientific validation.

## Fixed methods

Ridge reuses the unchanged Part 52 methods, including its mean-squared loss plus lambda=1 coefficient penalty. Both families use identical training-only finite medians, means and population standard deviations, fixed feature schema and constant-column handling. No test-set preprocessing fit or feature search.

Logistic minimises mean binary cross-entropy plus one-half the squared coefficient norm (lambda=1), with an unpenalised intercept. The numerical penalty value is fixed, not claimed to be optimally or equally tuned across loss families. Save raw linear decision scores for ranking; do not interpret them as calibrated probabilities.

Use deterministic float64 Newton steps, gradient-infinity tolerance 1e-9, at most 100 iterations, and an Armijo backtracking line search (coefficient 1e-4; at most 30 halvings). Start coefficients at zero and the intercept at the training-label prevalence logit. Require convergence and finite parameters; retain any failure instead of silently changing solver settings or discarding cases. Verify hand-derived zero-feature/intercept fixtures and scale-normalisation invariance before fitting the study models.

## Verification and storage

Bind prior reference scores, feature cache, protocol, methods, driver and fixture hashes before first fit. Version every model parameter, optimisation trace, membership record, paired prediction and metric. Raw feature arrays stay local and ignored. Independently reconstruct training-only transforms, linear scores and ridge normal equations/logistic first-order optimality; recompute ranking metrics separately. Prediction tolerance 1e-9 absolute/relative; metric tolerance 1e-12; logistic final-gradient verification tolerance 1e-8.

No new local LLM training, weapon/targeting/flight-control code, model optimisation for aircraft deployment or representation of a complete unmanned fighter is included. Standard statistical baselines and source-aware evaluation are existing methods; novelty and generalisable scientific impact remain open.
