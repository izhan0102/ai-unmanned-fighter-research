# Part 33 — Frozen-model official FD001 checkpoint evaluation

Date: 1 December 2026. This is the first numerical evaluation of official FD001 test features and RUL labels in this project. The archive had previously been CRC/source checked; prior training-development analyses did not load numerical official test values. I saved a protocol, synthetic tests, input/code hashes and configuration before test access. This is a local frozen analysis, not external preregistration or independent laboratory replication.

## Primary result: improvement with a substantial tradeoff

The predefined primary combined age/sensor model uses seed 20261202 and the 40-fit/40-calibration allocation. The comparator uses the same seed and arm with 60-fit/20-calibration. I did not choose a favorable test seed or refit any predictor.

| Metric | Original 60/20 | Candidate 40/40 |
|---|---:|---:|
| Eligible engines | 70 | 70 |
| Covered engines | 61 / 70 | 65 / 70 |
| Observed coverage | 87.14% | 92.86% |
| RMSE, cycles | 42.49 | 44.46 |
| MAE, cycles | 33.50 | 32.91 |
| Mean signed error, cycles | -5.22 | -13.29 |
| Mean interval width, cycles | 111.93 | 151.81 |

The primary candidate covers four more engines but has about 35.6% wider mean intervals and worse RMSE. MAE is slightly lower; that does not cancel the RMSE tradeoff. Negative mean signed error means predicted remaining life is lower on average in this subset. No operational cost function has established that either tradeoff is useful. This is not a complete coverage repair.

## Eligibility and label reconstruction

The source README states that test RUL is supplied at the final recorded cycle. I used terminal RUL plus final recorded cycle minus 100 to reconstruct the evaluation label at cycle 100. Prediction features are exclusively the observed cycle-100 settings/sensors (and cycle for relevant arms). Labels, final trajectory length and later sensor rows do not enter predictors. Synthetic tests explicitly check this separation. Engine IDs are local identifiers within each source split, not cross-split matches.

Seventy of 100 test trajectories include cycle 100. Thirty shorter trajectories are excluded by the rule frozen before numerical access; every unit's eligibility is recorded. This selection depends on recording duration and need not preserve exchangeability with the training calibration engines. Consequently these results are about the eligible test subset, not the entire simulated fleet or a conformal guarantee after selection. This is not the standard last-recorded-cycle benchmark, so published terminal-RUL scores are not directly comparable. Raw source labels are used as supplied, without a new cap.

## All frozen-model sensitivities

The following means and minima run over ten already-fitted models per arm/allocation, all evaluated on the same 70 test engines. They are not independent test samples, ensemble predictions or population confidence statements. RMSE and width are in cycles.

| Arm | Calibration engines | Mean model RMSE | Mean model coverage | Minimum model coverage | Mean width |
|---|---:|---:|---:|---:|---:|
| constant | 20 | 47.91 | 91.1% | 87.1% | 163.39 |
| constant | 40 | 48.08 | 89.6% | 77.1% | 156.42 |
| constant | 60 | 48.19 | 89.6% | 85.7% | 151.55 |
| age | 20 | 47.22 | 91.4% | 84.3% | 162.56 |
| age | 40 | 47.58 | 91.3% | 82.9% | 159.10 |
| age | 60 | 47.91 | 89.6% | 85.7% | 152.66 |
| sensors | 20 | 43.21 | 92.0% | 81.4% | 148.80 |
| sensors | 40 | 43.09 | 91.0% | 82.9% | 143.01 |
| sensors | 60 | 43.48 | 90.9% | 85.7% | 138.05 |
| age_sensors | 20 | 42.18 | 90.3% | 74.3% | 139.71 |
| age_sensors | 40 | 42.73 | 91.7% | 88.6% | 141.90 |
| age_sensors | 60 | 43.26 | 89.7% | 81.4% | 133.42 |
| checkpoint_constant | 20 | 47.03 | 91.6% | 85.7% | 162.95 |
| checkpoint_constant | 40 | 47.47 | 91.3% | 82.9% | 159.99 |
| checkpoint_constant | 60 | 47.88 | 89.7% | 85.7% | 152.91 |

For the combined 40/40 arm, mean model coverage is 91.71%, but minimum model coverage is 88.57% (62/70). The development minimum of 90% across splits therefore does not hold for every frozen model on this test subset. The original 60-fit/20-calibration arm has mean model coverage 90.29% and minimum 74.29%. Increasing calibration to 60 still does not establish a general remedy. All unfavorable seed and arm outcomes remain in the saved outputs; no test-based seed selection or adjustment followed.

## Verification and research decision

No new models were fitted. All 150 frozen predictors were evaluated once, producing 10,500 prediction rows. An independently implemented arithmetic checker reproduced label reconstruction, eligibility, every prediction/bound/coverage membership, all 150 metric rows, 15 aggregate rows, 100 paired allocation differences and the primary summary. Ten live and snapshot input hashes matched. Three new synthetic tests plus eight retained core tests passed before test access and during verification; these reruns are the same 11 tests, not 22 independent checks. The figure was visually inspected. Checks establish numerical consistency, not physical transfer or independent scientific replication.

I retain evidence of a coverage/width/error tradeoff rather than claim a solved limitation. The 40/40 candidate has completed one predefined selected-subset comparison with mixed outcomes, while sensitivity across seeds remains. The official FD001 test labels are now inspected and must never again be described as untouched in adaptive follow-up. Further modifications require a new defensible evaluation plan and explicit disclosure of this reuse. A new estimator, a publishable novel contribution, realistic fighter-engine dynamics and aircraft capability remain unestablished. Qwen was not trained or used for numerical prediction.

Source: unchanged dataset README `02_extractions/S18_readme.txt`, source ZIP URL/hash in `07_logs/part_27_dataset_audit.json`; numerical test member hashes in this result summary. Raw ZIP remains an ignored local dependency. Saved outputs include only the documented derived inventory/predictions, source hashes and reproducibility code; no new redistribution-rights claim is made.

Artifacts: `00_admin/rul_official_checkpoint_protocol_v0_1.md` and freeze; `06_experiments/results/rul_official_checkpoint_v0_1`; `05_figures/rul_official_checkpoint_v0_1`; `07_logs/part_33_official_checkpoint_checks.json`.
