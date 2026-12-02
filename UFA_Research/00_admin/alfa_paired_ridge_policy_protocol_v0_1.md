# Paired offline ridge baseline: unknown-input policy sensitivity

Date: 2 December 2026. Saved after the annotation consistency gate and before feature export, model fitting or predictive scores. This is a new small statistical baseline, not a reproduction of P41's federated LSTM or an aircraft controller.

## Question and fixed evaluation population

Does adding the explicitly unannotated sequence to training under the artifact's assumed-zero labels change ranking on the same source-labelled evaluation cases, relative to quarantining it? Unknown truth is never invented for evaluation. Both arms evaluate only the same 46 non-unknown sequences.

Use all 12 date-hour keys in that labelled population as leave-one-session-proxy-out folds. Each proxy is held out once; all its sequences stay together. These are metadata proxies from one platform/corpus, not independently verified vehicles or physical sorties. Check no raw-name candidate crosses each train/evaluation boundary; content lineage is still not verified for every candidate.

In both arms exclude known-labelled grid rows within an inclusive ±200,000,000 ns band around the exact earliest annotation message. Apply the same mask in training and evaluation; it addresses the documented annotation timing uncertainty conservatively without asserting true event time. The unknown has no onset and is never evaluated. The gate only established internal annotation consistency, not independent physical truth.

Arm `quarantine`: train on labelled rows from the other 11 proxies. Arm `include_assumed_zero`: the identical rows plus all 2,054 unknown rows using their original artifact-zero labels, explicitly as a sensitivity condition. The unknown's distinct date-hour key never equals a labelled held-out proxy. This experiment isolates a training-data policy; it is not a comparison of evaluation populations or a declaration that the unknown was normal.

## Fixed feature and model definition

Use exactly the 52 primary feature names from the reviewed author `TOPICS` mappings plus `RESIDUALS`. Do not use annotation fields, labels, onset metadata, relative/absolute time, source IDs, names or the four `LEAKY_TOPICS` error variables as predictors. Feature schema is taken from code, not selected using predictive outcomes. Reuse the unchanged offline per-sequence preprocessing; its within-sequence forward/backward filling is retrospective and does not establish causal online inference.

A single fixed model family: linear ridge score on binary labels. No neural model, local LLM, hyperparameter sweep or adaptive feature search. For each training arm, treat nonfinite features as missing; fill using its training-only finite median (zero if wholly missing), then training-only mean and population standard deviation (scale one for an effectively constant column). Do not fit preprocessing on held-out features. Every retained row has equal fitting weight; temporal rows are correlated.

Minimise `mean((y - intercept - Z beta)^2) + ||beta||^2` with unpenalised intercept, fixed lambda=1. Solve the 52-dimensional normal equations in float64; intercept is training-label mean after centring features. Scores are unbounded rankings, not calibrated probabilities. Save every fitted parameter and exact train/evaluation membership. Expected fits: 12 proxies × 2 policies = 24, conditional on usable inputs; retain any failure.

## Prespecified metrics and summary

Primary: mean over eligible held-out proxies of paired average-precision differences, `include_assumed_zero - quarantine`. Average precision uses the non-interpolated distinct-score/tie-block definition. No-positive cases have undefined AP and are reported/excluded explicitly, not replaced by zero; AUROC requires both classes. Report every proxy's AP, AUROC, positive prevalence (constant-score AP reference), counts and policy difference. Validate metrics on fixed hand-derived tie/perfect/reverse fixtures before fitting.

Secondary: pooled out-of-fold AP/AUROC with a warning that scores come from different fits; descriptive paired differences, wins/losses/ties (1e-12 metric tolerance), and leave-one-proxy-out sensitivity of the mean difference. These are descriptive diagnostics, not confidence intervals or proof of independent replications. No row-bootstrap significance, thresholds, F1, alarm counts, false-alarm exposure or deployment claim.

No model selection uses evaluation outcomes. If the baseline is weak, a policy effect is small/negative, or sessions disagree, preserve the result rather than tune it away. All future adaptive work must acknowledge that these outcomes are inspected.

## Integrity and checks

Bind the source archive, label gate, feature cache, source/helper code, protocol and fit configuration hashes before the first model fit. Keep original feature arrays in ignored local storage; version their hashes, score/label rows, parameters, membership, metrics and figures. Reproduce score coverage and preprocessing/linear predictions independently, and recompute AP/AUROC from saved scores with a separate standard-library implementation. Prediction tolerance is 1e-9 absolute/relative; metric tolerance 1e-12. No downloaded author training entry point is executed.

This measures a bounded offline data-policy effect. It cannot establish a novel main contribution, true healthy/fault state of the unknown, published-score errors, real-time detector reliability or unmanned-fighter capability.
