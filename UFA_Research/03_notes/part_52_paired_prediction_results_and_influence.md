# Part 52 — A measured policy effect, with heterogeneous and fragile aggregate direction

Date: 2 December 2026. First paired predictive experiment for this ALFA policy question. The frozen run and all outcomes are retained without retuning.

## What was actually trained

I fitted 24 small linear ridge-score models: two fixed data policies across 12 leave-one-date-hour-proxy-out evaluations. Each has 52 coefficients plus an intercept, with training-only imputation and scaling. No Qwen/LLM weights were trained, downloaded or changed. This is an offline statistical baseline, not the published federated LSTM, an aircraft dynamics model or an operational warning system.

The two arms evaluate the same 46,967 source-labelled rows from 46 sequences, after the identical 144-row annotation-timing exclusion. The unknown sequence is absent from evaluation in both arms. In the inclusion arm alone, its 2,054 original artifact-zero rows are added to training under an explicitly uncertain assumed-normal condition.

## Primary result

| Quantity | Quarantine unknown | Include under assumed-zero labels |
| --- | ---: | ---: |
| Mean AP over the 12 held-out proxies | 0.768486 | 0.784328 |
| Same evaluation rows | 46,967 | 46,967 |

The mean paired AP difference, inclusion minus quarantine, is **+0.015842**. This is an absolute AP difference, not a percentage accuracy increase. The mean constant-score AP reference across these proxies is 0.159122; it reflects their positive-label prevalence, not a fitted rival model.

The result is heterogeneous: inclusion increases AP in six proxies, decreases it in four, and ties in two at the predefined 1e-12 tolerance. The median paired AP change is only **+0.00005593**. Every proxy is retained in `paired_session_differences.csv`; the largest effects are not used to select a new model or feature set.

The strongest positive effect occurs in proxy `2018-07-30-16`, where AP changes from 0.708147 to 0.965642, a +0.257496 difference. The largest negative effect is `2018-09-11-15`, changing from 0.338006 to 0.272548, a −0.065458 difference. These observations describe this baseline's ranking against supplied labels. I have not identified a physical explanation for either change.

## Prespecified influence diagnostic and contrary secondary direction

When each proxy is omitted from the summary in turn, the mean paired AP difference ranges from **−0.006127 to +0.023233**. In particular, omitting the most positive proxy reverses the aggregate direction. This is a descriptive deletion diagnostic, not a confidence interval, significance test, additional independent dataset or refitted model experiment.

Secondary pooled out-of-fold metrics are:

| Metric | Quarantine | Include assumed zero |
| --- | ---: | ---: |
| Pooled AP | 0.598813 | 0.619333 |
| Pooled AUROC | 0.752607 | 0.749516 |

Pooled AUROC moves in the opposite direction from pooled AP. Scores in the pooled calculation come from different fitted models; the within-proxy macro AP endpoint remains primary. No policy dominates all reported metrics, and no threshold, F1, alarm rate or detection-delay conclusion follows.

## What the comparison permits

This experiment establishes that including the ambiguous input can change a fixed model's ranking on the common labelled cohort, unevenly across proxies. It does **not** establish that quarantine improves predictive performance. A higher observed AP under inclusion does not establish that the unknown sequence was actually normal.

The contrast combines additional feature-distribution information, the assumed-zero labels and changes in training-fitted centring/scaling. The exported feature matrix contained no nonfinite cells, so the predefined imputation fallback was not exercised. This comparison does not isolate label assignment from the other consequences of adding the input. The effect is specific to one fixed ridge baseline, one source-label convention, one retrospective preprocessing pipeline and one corpus. It cannot be transferred to the published neural model or to real aircraft without new evidence.

The explicit unknown-quarantine manifest remains my data-validity default. I do not choose a truth label for an unannotated case based on which policy gives a higher test score. The earlier population difference and this predictive sensitivity answer different questions.

## Verification and reproducibility

All seven hand-derived rank-metric fixtures passed before fitting. The independent checker reconstructed all 24 training-only preprocessing transformations, verified membership for 1,128 fit/sequence entries, checked train/evaluation proxy and raw-name separation, and reproduced every one of the 46,967 paired score rows. Maximum prediction difference was zero on this machine. The largest ridge normal-equation residual was approximately 8.33e-17.

Separate standard-library tie-block AP and concordance AUROC calculations reproduced all session and pooled metrics to 1e-12. The leave-one-proxy summary was reproduced independently. Linear algebra checks still use NumPy; this is not a second independent solver or physical ground-truth validation.

Every model parameter, fit membership, prediction, metric and configuration is archived. The raw feature cache remains local with its SHA-256. The figure shows every proxy and the prespecified influence diagnostic and passed visual inspection. Runtime of the 24-fit run was about 8.93 seconds here; this is a recorded run time, not a general hardware benchmark.

## Research decision

Excluding the unknown input did not yield a consistent AP advantage for this baseline. I retain the mixed result and aggregate-direction sensitivity. No post-outcome tuning was performed. The prototype method is standard, and novelty of the wider empirical study remains unestablished.

These evaluation outcomes are now inspected. Any later model choice using them is development work, not an untouched confirmation. A separate, explicitly scoped robustness or external-data study is needed before broader conclusions. Neither better aircraft performance nor an integrated unmanned-jet solution has been demonstrated.

Protocol: `00_admin/alfa_paired_ridge_policy_protocol_v0_1.md`. Frozen configuration, 24 parameter files, membership, all paired predictions and results: `06_experiments/results/alfa_paired_ridge_policy_v0_1/`. Independent checks: `07_logs/part_52_paired_prediction_checks.json`. Figure, exact values and provenance: `05_figures/alfa_paired_policy_v0_1/`.
