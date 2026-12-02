# Part 51 — Annotation consistency and a frozen paired baseline

Date: 2 December 2026. Data-validity gate and experiment design completed before predictive outcomes.

## Label consistency, without inventing physical truth

I inspected the already acquired failure-status CSVs under a saved gate protocol. All 37 annotation files across 36 folders are nonempty, readable, time-ordered and positive throughout, covering 2,203 annotation rows. This is consistent with the artifact's use of the earliest annotation message as its onset boundary. It does not independently prove the physical fault time or the health of unannotated intervals.

The [dataset description](https://arxiv.org/html/1907.06268v2) states that annotation recording may lag the fault by up to 0.2 seconds. Before fitting, I chose a conservative inclusive ±0.2-second band around each known sequence's earliest annotation message and excluded those rows from both known-labelled training and evaluation. This removes 144 rows. It is a predefined treatment of timing uncertainty, not proof that every remaining label is physically exact.

The explicit unknown retains its original artifact-zero labels only in a training sensitivity arm. It is never scored as healthy or faulty in evaluation. The comparison evaluates the same 46 source-labelled sequences and 46,967 retained rows in both arms.

## A small, fixed statistical model

I selected one transparent ridge-score baseline, not another LLM or a neural reconstruction of the published model. The 52 predictor names are fixed by the reviewed author's primary mappings and residual definitions. Labels, annotation times, source identifiers, filenames, relative time and four explicitly declared proxy-error variables are excluded. This does not establish that all remaining physical measurements are free from benchmark-specific correlations.

I retained the original per-sequence offline preprocessing, including forward/backward filling, and exported no physical feature values to Git. The local feature cache is hash-bound. This preprocessing is retrospective; it cannot support causal online-inference or flight-control claims.

Each of the 12 labelled date-hour proxies is held out once. The quarantine arm trains on the other labelled proxies. The include-assumed-zero arm adds the 2,054 unknown rows to that identical training population. Evaluation inputs and labels stay fixed. Exact raw-name candidates are checked for train/evaluation separation; physical-flight independence and complete raw-content lineage remain unverified.

For each fit, missing-value medians, feature means and standard deviations use training rows only. The fixed objective is mean squared binary-label error plus lambda=1 times squared coefficient norm, with an unpenalised intercept. In the conventional sum-squared-loss form this corresponds to alpha equal to the training row count, not the default alpha=1 of a library estimator. The [ridge reference](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html) documents the standard regularised least-squares form; my implementation uses NumPy directly. No hyperparameter or feature search was performed.

The primary endpoint was frozen as the mean paired within-proxy average-precision difference, include-assumed-zero minus quarantine. AP is a rank metric, not classification accuracy or a probability calibration score. Its [reference definition](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html) uses recall-increment-weighted precision at distinct thresholds, without trapezoidal interpolation. Seven hand-derived metric fixtures, including ties and single-class cases, passed before fitting. AUROC is secondary; no thresholded alarm metric is produced.

## Preserved design limits

There are 24 planned fits: one model per policy for each held-out proxy. Rows are correlated, and proxies come from one platform/corpus; I do not treat them as independent vehicles or use row-bootstrap significance. Primary summaries, every proxy result, a constant-score AP reference, pooled secondary metrics and a descriptive leave-one-proxy-out mean sensitivity are prespecified. A small, negative or heterogeneous result must remain visible.

Gate evidence: `04_data/alfa_annotation_value_gate_v0_1/`. Frozen model protocol: `00_admin/alfa_paired_ridge_policy_protocol_v0_1.md`. Feature/cache metadata: `04_data/alfa_paired_policy_features_v0_1/`. Independent mask/schema checks: `07_logs/part_51_feature_mask_checks.json`. Hand-derived metric checks: `07_logs/part_52_rank_metric_fixtures.json`. Raw features remain in ignored local storage.
