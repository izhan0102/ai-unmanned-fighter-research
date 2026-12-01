# Part 31 — Diagnosing interval undercoverage

Date: 1 December 2026.

I froze a descriptive diagnostic protocol before computing this batch. I already knew the weakest partition and its 12/20 coverage, so this is post-result development analysis, not a blinded confirmation. This remains a simulated civil-engine maintenance study, with no demonstrated transfer to unmanned aircraft or fighter engines.

## What the saved outcomes show

For the combined age/sensor model in seed 20261209, four true remaining lifetimes lie below their intervals and four above. The failure is bidirectional; the observed misses cannot be described solely as systematically optimistic or pessimistic predictions. The unchanged calibration radius is 45.8835 cycles, the 19th smallest of 20 absolute calibration errors. Calibration mean absolute error is 28.4758 cycles and validation mean absolute error is 34.2381 cycles. Calibration mean true RUL is 120 cycles; validation mean is 107.5. These are descriptions, not causal explanations.

Applying the same rank-19 calculation to the 20 validation errors gives 68.4791 cycles. This uses held-out outcomes and is strictly a hindsight diagnostic. It is not a usable repair, and it is not the minimum radius needed for 90% empirical coverage: rank 19 covers at least 19/20 of that particular sample when applied retrospectively. I did not replace the original radius or report an improved method.

The figure retains every combined-arm split. A small calibration set can produce noticeably different residual order statistics across partitions. These results show sensitivity in this setup; they do not isolate calibration sample size as the cause or prove violation of a marginal conformal guarantee. The partitions overlap and are not independent trials.

## Feature comparison and limits

I saved all 25 cycle-100 feature means for calibration versus validation in the weakest split, with differences divided by the original fit-only scales. Cycle is identical by construction; constant columns remain recorded. For example, setting 1 differs by about 0.654 fitted scale units. A mean difference is not a distribution-shift test, cannot diagnose a causal mechanism, and does not justify dropping features. Fitted scales come from all fitting cycles, so these are not calibration-group standard deviations. No features were selected or altered.

## Verification and preserved evidence

The script checks all 2,000 saved residuals and interval endpoints, all 50 calibration radii and miss-direction counts. A separate decimal-arithmetic check reproduced each radius and count and matched the original 50 coverage metrics. Rerunning produced identical numeric CSV/JSON files. The PNG was visually inspected. This verifies arithmetic and provenance, not the physical validity or novelty of a predictor. No model was fitted, Qwen weights changed, official test data read, or prior research output overwritten.

## Next experiment, before any compilation

A useful next candidate is a separately frozen comparison of calibration allocation sizes, retaining the same estimator and reporting prediction error, interval width, coverage, and loss of fitting data together. The known dataset is now development evidence; reusing it cannot create independent confirmation. Any such experiment needs an explicit allocation/seed rule and unchanged baselines before execution. An apparent improvement must survive an untouched evaluation design before being described as a repair. I will not tune a radius against these validation outcomes or claim a new method from standard recalibration.

This batch narrows the failure description. It does not yet fix coverage, establish a novel contribution, or supply an unmanned-aircraft development solution.

Artifacts: frozen protocol and input hashes in `00_admin`; executable audit in `06_experiments/diagnose_rul_intervals_v0_1.py`; all-group metrics, 40 weakest-split engine rows, all-feature means and summary in `06_experiments/results/rul_interval_diagnostic_v0_1`; figure/provenance in `05_figures/rul_interval_diagnostic_v0_1`; verification in `07_logs/part_31_diagnostic_checks.json`.
