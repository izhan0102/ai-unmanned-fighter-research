# Part 29 — First fitted civil-maintenance baselines

Date: 1 December 2026. Status: completed frozen local feasibility check with negative comparisons retained. Standard regression and conformal methods; no novel-method or aircraft-capability claim.

## What the next step meant in practice

I first reviewed the dataset-generating paper and closely related RUL/conformal/baseline work (Part 28). That review rules out treating grouped splits, conformal intervals or operating-condition normalization as inventions of this project. I then specified a limited question, froze code and unit assignments, fitted the predeclared models, and evaluated them once.

The question was whether current readings distinguish remaining life at a common age of 100 cycles in FD001. Every unit reaches this checkpoint in the previously audited training source. This is an internal, retrospective simulation-data question, not an official NASA test score, a fighter-engine result or a deployed maintenance policy.

## Actual training and separation

This batch **did fit four small numerical predictors**. The constant model learns a weighted target mean; the three ridge arms learn numerical coefficients. This is model training. No Qwen weights were trained/fine-tuned, no new Qwen inference occurred, and no neural network or physical engine simulator was trained or built.

The frozen split assigns 60 engine units (12,730 recorded cycles) to fitting, 20 distinct units to calibration and 20 distinct units to internal validation. All model/scaler estimates use fitting units only. Calibration residuals set interval radii; validation scores do not select features, alpha or models. Official test trajectories and test-RUL values remain unanalysed. Previous source auditing already exposed training run lengths, so this is not researcher-blinded confirmation.

Training labels are uncapped final recorded cycle minus current cycle. At prediction time only the observed current row is used; engine ID, completed life and future observations are excluded from features. All engines are observed at cycle 100 for calibration/validation. One row per calibration engine avoids treating thousands of correlated cycles as independent calibration units; it does not establish physical-engine exchangeability.

All models share engine-balanced fitting weights. Ridge uses fixed alpha=1, fitting-only standardized features, an unpenalized intercept and nonnegative point clipping. The constant baseline and all negative results were predeclared. Seven source/input artifacts and explicit PCG64 split IDs were frozen before first model fitting.

## Internal validation results

Each row below concerns the same 20 internal validation engines at cycle 100. Lower RMSE/MAE is better; interval coverage must be read with its width and small sample count.

| Predefined arm | RMSE, cycles | MAE, cycles | Mean signed error, cycles | Interval-covered engines | Mean interval width, cycles |
|---|---:|---:|---:|---:|---:|
| Constant | 40.64 | 33.10 | +22.83 | 19/20 (95%) | 154.83 |
| Age only | 43.54 | 36.13 | +27.66 | 18/20 (90%) | 145.19 |
| Sensors/settings | 41.57 | 35.63 | +29.16 | 16/20 (80%) | 110.77 |
| Age plus sensors/settings | 41.14 | 35.63 | +28.92 | 13/20 (65%) | 89.95 |

The sensor-containing arms improve point RMSE relative to age only by about 1.96 and 2.40 cycles. **Neither beats the constant baseline**, and their signed positive biases are larger. It would be misleading to report only the favorable age-only comparison. At a common checkpoint, the age-only predictor necessarily outputs the same value for all evaluated engines; its fitting slope was learned across fitting cycles, not from the validation fleet.

Point estimates exceed the true remaining life on 16/20 constant cases and 17/20 cases for each other arm. These are descriptive positive-error counts, not probabilities of an operational engine failure. No maintenance threshold, automatic action or physical safety conclusion is defined.

## What the interval result does and does not mean

For each fixed model, the radius is the 19th smallest of 20 absolute residuals at the same checkpoint on calibration engines. This is the standard finite-sample rank for nominal 90% split conformal intervals. Reported intervals are nonnegative at the lower bound; every prediction and interval miss is saved.

The combined model's 13/20 realized coverage is materially below the nominal 90% reference in this particular fleet. That is an observed limitation; it is not a proof that a marginal conformal theorem is false. The theorem concerns appropriate exchangeability and averaging over calibration/new examples, not an assurance that every realized 20-engine validation set reaches the nominal fraction or that every subgroup is covered. No per-engine failure guarantee follows.

Calibration units' mean true RUL at cycle 100 is 112.30 cycles; internal validation units' mean is 82.75. This descriptive split difference is visible after execution and is not a causal explanation established by the experiment. I do not reassign engines or enlarge radii after seeing it. Narrower intervals in this run coincide with more misses; neither width nor coverage alone establishes useful uncertainty.

## Runtime and verification

The recorded fitting/calibration/validation loop took about 0.036 seconds; source loading, process startup and archival operations are outside that timer. Whole-process peak working set was 72,691,712 bytes on the local run. These are laptop feasibility observations, not per-model peak measurements, a comparison against deep models or airborne real-time limits.

Saved JSON contains all fitted coefficients/scalers and radii; CSV contains 80 calibration and 80 validation predictions across four arms. Source snapshots preserve the exact seven frozen artifacts. A separate verifier refits the ridge objective by augmented least squares instead of the primary normal-equation solve, checks every prediction/target, independently recomputes metrics and radii, confirms unit separation and reruns eight pipeline tests. Float tolerances are explicit; no models were retuned. The verifier's initial one-element NumPy scalar-conversion error was corrected using `.item()`; primary frozen code, coefficients and results were unchanged.

## Decision for the research paper

The narrow sensor-versus-age feasibility question has a descriptive positive answer, but the stronger constant comparison prevents an overall predictive-improvement claim. This is not yet a convincing main paper contribution. It establishes that small CPU-only baselines and explicit validation are practical locally, while revealing why a more complex-looking model and a nominal interval label are insufficient evidence.

Do not tune this frozen run or launch a large neural-model search to make its story look better. A next study must specify a literature-grounded question and a separately frozen repeated engine-level evaluation, with a suitable checkpoint/target contract and strong baselines. Repeated splits of the same 100 units would be robustness checks, not newly independent engines. The existing internal validation results then become development evidence.

This remains a candidate civil aircraft-health strand. Its connection to unmanned jets is generic subsystem maintenance, not autonomous flight, combat use or an entire aircraft-development solution. The original instruction work remains a separate bounded software strand. A final paper scope and novelty claim still require a defensible gap; compilation remains deferred.
