# Part 32 — Fixed-budget fitting and calibration allocations

Date: 1 December 2026. I froze the protocol, code and all 30 allocations before these fits. The question was informed by previous outcomes, so this is a development experiment on known simulated civil-engine data. It does not establish transfer to unmanned aircraft.

## Design and complete results

I retained the ten seeds, all five arms, fixed cycle-100 checkpoint, original regression/standardisation/interval methods and nominal 90% calibration rule. Within each seed the same 20 validation engines are used. Calibration grows by moving predefined engines out of fitting: 60/20/20, 40/40/20, 20/60/20. Thus the experiment changes both fitting and calibration data and cannot isolate a pure causal effect of calibration-set size. All assignments were frozen without looking at the new results.

| Arm | Fit / calibration | Mean RMSE (cycles) | Mean coverage | Minimum coverage | Splits below 90% | Mean width (cycles) |
|---|---:|---:|---:|---:|---:|---:|
| constant | 60 / 20 | 44.24 | 90.0% | 75% | 4 / 10 | 163.39 |
| constant | 40 / 40 | 44.21 | 88.0% | 75% | 5 / 10 | 156.42 |
| constant | 20 / 60 | 44.66 | 87.5% | 75% | 5 / 10 | 151.55 |
| age | 60 / 20 | 44.16 | 90.5% | 75% | 4 / 10 | 162.56 |
| age | 40 / 40 | 44.19 | 89.0% | 75% | 4 / 10 | 159.10 |
| age | 20 / 60 | 45.11 | 88.5% | 75% | 4 / 10 | 152.66 |
| sensors | 60 / 20 | 40.16 | 92.5% | 75% | 2 / 10 | 148.44 |
| sensors | 40 / 40 | 39.84 | 91.0% | 75% | 3 / 10 | 142.71 |
| sensors | 20 / 60 | 39.72 | 89.5% | 75% | 4 / 10 | 137.98 |
| age_sensors | 60 / 20 | 38.96 | 92.0% | 60% | 1 / 10 | 139.36 |
| age_sensors | 40 / 40 | 39.09 | 94.5% | 90% | 0 / 10 | 141.62 |
| age_sensors | 20 / 60 | 39.39 | 92.0% | 80% | 3 / 10 | 133.43 |
| checkpoint_constant | 60 / 20 | 44.15 | 90.5% | 75% | 4 / 10 | 162.95 |
| checkpoint_constant | 40 / 40 | 44.20 | 90.5% | 75% | 3 / 10 | 159.99 |
| checkpoint_constant | 20 / 60 | 45.24 | 87.5% | 75% | 5 / 10 | 152.91 |

The combined arm at 40/40 has 94.5% mean observed coverage and minimum 90% (18/20). At 60/20 it had 92% mean and minimum 60%. Mean RMSE rises from 38.96 to 39.09 cycles and mean interval width rises from 139.36 to 141.62 cycles. At 20/60 mean coverage returns to 92% and minimum falls to 80%; three splits fall below 90%. The constant baselines do not show a universal coverage improvement as calibration grows. More calibration data is therefore not a demonstrated general repair in this experiment.

The 40/40 combined configuration is a candidate for further evaluation, not a selected or independently confirmed solution. It was one of three allocations examined on the same known dataset. I have not tuned a radius against validation outcomes, nor overwritten any original result. Per-seed metrics and paired differences retain unfavorable comparisons. The figure shows every seed for the combined arm and both constant baselines; the machine-readable table retains the sensor-only and age-only arms too.

## Verification and a verifier correction

I fitted 150 predictors and saved 9,000 calibration/validation prediction rows. Fifty fits are exact repetitions of the original 60/20 allocation, not 50 new independent model discoveries. Independent augmented-least-squares refits checked all 150 models and predictions, 15 aggregate rows and 100 paired contrasts. The 50 baseline metric groups reproduced the earlier results. Three allocation/rank tests and eight retained core tests passed both before fitting and during verification.

The first frozen verifier failed an exact coverage-boolean comparison because independently refitted calibration radii differ by floating-point roundoff at interval endpoints. I preserved that verifier in the freeze and source snapshot, and added version 0.2. It retains independent numerical refit/radius/endpoint checks with explicit tolerances, and verifies exact saved coverage membership using the original saved prediction and radius. Version 0.2 passed. No production model, split or result was changed to obtain that pass. The correction and checker hash are logged.

Only 87 distinct validation engines occur across the repeated partitions. Each allocation has 200 validation appearances per arm; 600 appearances across allocations are not 600 independent engines. No population significance test or per-engine guarantee follows. Mean RMSE is the mean of ten per-split RMSE values. Nominal marginal coverage does not guarantee each finite validation group reaches 90%. The experiment is not a new estimator or a novelty result.

## Research decision

I will retain the 40/40 allocation as a development candidate and the original allocation as a mandatory comparator. Before claiming a repair, the next protocol must address evaluation on data not used to choose this allocation, without hiding reuse or changing methods after evaluation. Any additional operating-condition or dataset study must first justify compatible labels, features and assumptions; a different subset is not automatically fighter-engine evidence. A paper contribution and independent evaluation remain open. Compilation should wait.

No Qwen training, official-test access, flight dynamics, aircraft control or targeting work occurred in this batch. This is a maintenance uncertainty study within the broader literature project.

Artifacts: `00_admin/rul_allocation_protocol_v0_1.md` and freeze; `04_data/rul_allocation_v0_1/splits.json`; `06_experiments/results/rul_allocation_v0_1` (all models, predictions, metrics, deltas and frozen source copies); `05_figures/rul_allocation_v0_1`; `07_logs/part_32_allocation_checks.json` and verifier-correction log.

For the combined 40/40 versus 60/20 paired comparisons, RMSE increased in 4/10 splits, coverage increased in 2/10, and width increased in 6/10. These counts describe overlapping partitions, not independent successes.
