# Part 30 — What persists across repeated engine splits

Date: 1 December 2026. Status: completed frozen development robustness audit. Standard numerical predictors on simulated civil-maintenance data; not a novel method, an official test evaluation or unmanned-aircraft capability.

## Why repeat the first run?

Part 29's sensor-containing models did not beat a constant on its one internal split. That result is retained, but one partition is too narrow a basis for declaring sensors useful or useless. I froze ten further partitions before fitting, preserved all inherited model settings and added one standard checkpoint-matched constant comparator. No seeds or models were discarded.

All data are from the same previously inspected 100 FD001 simulated training engines. Seeds 20261202–20261211 each assign 60 engines to fitting, 20 to calibration and 20 to validation. The first seed-20261201 run is historical context and is excluded from the new ten-split aggregates. Every split is internally engine-disjoint, but units recur across splits and can occupy different roles in different partitions.

## What remained fixed

The inherited constant, age ridge, sensors/settings ridge and age+sensors/settings ridge use the exact source-hashed core from Part 29: current-row features, uncapped targets, engine-balanced all-cycle fitting, fitting-only standardization, alpha=1, nonnegative point clipping, cycle-100 evaluation and 20-engine rank-19 calibration. No model search, new feature, RUL cap, checkpoint change or official test values.

The secondary `checkpoint_constant` predicts the fitting engines' mean RUL at cycle 100, using one equally weighted observation per fitting engine. It differs from the inherited all-cycle constant in its fitting objective. This is a standard stronger comparison, not an isolated causal test of stage matching or a new estimator. Other primary models were not changed to checkpoint-only fitting.

## Repeated results

These are averages/ranges over the ten declared splits. **Mean per-split RMSE** means the average of ten RMSE values, not a silently pooled error statistic. Interval coverage is an observed fraction in each 20-engine validation partition.

| Predefined arm | Mean per-split RMSE, cycles | Mean observed coverage | Split coverage range | Mean interval width, cycles |
|---|---:|---:|---:|---:|
| Inherited all-cycle constant | 44.24 | 90.0% | 75–100% | 163.39 |
| Age only | 44.16 | 90.5% | 75–100% | 162.56 |
| Sensors/settings | 40.16 | 92.5% | 75–100% | 148.44 |
| Age + sensors/settings | 38.96 | 92.0% | 60–100% | 139.36 |
| Checkpoint-matched constant | 44.15 | 90.5% | 75–100% | 162.95 |

The combined model beats each constant comparator in 9/10 splits; sensors/settings alone beats each in 7/10. Its mean paired RMSE difference is −5.28 cycles against the inherited constant and −5.19 against the checkpoint constant. One split still favors the constants. All per-split values and all 60 sensor-versus-baseline paired contrasts are archived.

This changes the interpretation of the first result: its unfavorable constant comparison was not the predominant pattern under these predefined partitions. It does not invalidate or replace that first result. The repeated evidence supports further feasibility work on sensor information in this particular setup; it does not prove a generally superior prognostic method, practical maintenance utility or a new contribution.

## Average interval coverage hides a weak split

For the combined arm, seed 20261209 covers only 12/20 validation units (60%) with average width about 91.77 cycles. Across all ten splits the mean coverage is 92%, while one split is below nominal 90%. The complete range remains important: the mean does not make every split, engine or life stage reliable.

This is not proof of a mathematical contradiction in marginal conformal coverage. Calibration-set randomness and the realized finite validation fleet remain relevant; assumptions for physical engines and operating shifts have not been established. No operational failure probability, per-engine guarantee or new calibration repair is claimed. Nor does a wide interval become useful merely by covering more cases; both widths and misses are retained.

## Repeated appearances are not new engines

Each arm has 200 validation appearances across ten partitions, involving 87 distinct source engines. These are not 200 independently acquired engines, and the five arms do not supply five independent fleets. The entire source still contains 100 previously audited simulated units. Source-unit appearance counts are saved. No naive confidence interval, significance test or population-size claim treats overlapping appearances as independent.

The frozen protocol, explicit IDs and source snapshots improve inspectability; they do not make this a researcher-blinded external test. All future choices informed by these results must treat them as development evidence. Official test trajectories and test-RUL values remain unanalysed.

## Training, resources and verification

This batch fits 50 small numerical predictors: five arms for each of ten partitions. Qwen weights remain unchanged and no new Qwen inference occurs. There are 1,000 calibration rows and 1,000 validation rows across arms, 50 metric rows and 60 paired-contrast rows. Models/scalers/radii and every prediction are preserved.

The fitting/calibration/validation loop took approximately 0.454 seconds locally, excluding source loading, process startup, serialization and graphing. The whole-process OS peak working set was 72,716,288 bytes. These are modest-pipeline laptop measurements, not per-model peak memory, an airborne timing guarantee or a deep-model benchmark.

An independent augmented-least-squares calculation reproduced all 50 fitted models and checked all 2,000 predictions, targets, rank-19 radii, per-split metrics, paired differences and aggregate summaries. Eleven frozen source/input artifacts match their live and archived snapshot hashes. Three new robustness tests plus eight retained pipeline tests pass. The primary old core and earlier experiment artifacts were not modified. The PNG/SVG figure was visually inspected, and its numeric inputs and hashes are retained.

## Research decision

Continue investigating this data strand rather than dismissing it from a single unfavorable split. Do not jump from a 9/10 descriptive comparison to a paper-level novelty or safety claim. The methods are established and the dataset is simulated commercial maintenance, with only one condition/checkpoint examined here. The next useful analysis must isolate a specific, literature-grounded limitation—especially what the average uncertainty summary misses—before any algorithmic change or official test evaluation. The final contribution and scope remain open, and compilation remains deferred.

This is generic aircraft subsystem-health research. It does not demonstrate unmanned-jet control, physical design, combat capability or an entire aircraft-development solution. The instruction-parser study and dated physical-aircraft source review remain separate strands in the archive.
