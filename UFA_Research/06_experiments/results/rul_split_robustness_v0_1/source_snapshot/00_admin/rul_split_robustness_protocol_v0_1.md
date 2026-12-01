# Repeated engine-split feasibility audit v0.1

Date: 1 December 2026. Freeze before fitting any new split. This follows the first internal FD001 checkpoint experiment; it is a development robustness audit, not independent confirmation, a novel algorithm or aircraft validation.

## Questions

Does the first split's point-error ordering recur across ten predefined engine partitions? How variable are observed interval coverage and width? Does including a checkpoint-matched constant comparator change the interpretation? These questions concern standard CPU-only predictors on simulated civil-maintenance data. No Qwen learning/inference, simulator construction or aircraft command.

## Data, split design and unchanged primary arms

Use the same SHA-identified `train_FD001.txt` and frozen `rul_checkpoint_core_v0_1.py`. Preserve the original seed-20261201 experiment untouched. New seeds are all integers 20261202 through 20261211 inclusive, selected before running, with no filtering/rerolling. For each seed use NumPy PCG64 on sorted unit IDs and assign 60 fitting, 20 calibration and 20 validation engines. Store all explicit partitions before evaluation. Every split is internally engine-disjoint; engines recur between splits.

The four inherited arms are constant, age-only ridge, settings/sensors ridge and age+settings/sensors ridge. Preserve their all-cycle, engine-balanced fitting weights; alpha=1; fitting-only scaler; current-row features; uncapped final-cycle-minus-current-cycle target; nonnegative clipping; one cycle-100 calibration/validation observation per unit; and rank-19 absolute-residual calibration at nominal 90%. No new features, hyperparameter search, checkpoint changes, RUL caps, validation-selected models or official test data.

## Added secondary comparator

`checkpoint_constant` learns the mean true RUL at cycle 100 among fitting engines only, using one row/equal weight per fitting engine. It then predicts that same scalar for every calibration/validation unit, with its own calibration radius. This is a standard stage-matched comparator, not a new method. It differs from the inherited constant's all-cycle fitting objective; comparison does not isolate a causal effect of stage matching. Other primary arms are not refit on checkpoint-only rows.

All five arms are reported on identical calibration/validation units within each split. There are 50 fitted predictors, 1,000 calibration prediction rows and 1,000 validation prediction rows across arms. Per arm there are 200 validation appearances, not 200 new independent engines.

## Outputs and comparisons

Save per-split models, scalers, radii, fitting row counts, source/config hashes, all predictions, point/interval metrics and runtime boundaries. Compute paired RMSE differences for sensor-containing arms versus age, the inherited constant and the new checkpoint constant. Report every split, signs/counts, means, medians and ranges. Report mean **per-split RMSE**, not a silently pooled RMSE, and mean/range of per-split observed coverage and interval width. Do not treat seed count or repeated engine appearances as independent sample size for confidence intervals or significance tests.

Record validation appearances per underlying unit and the number of unique validation units. Report how many splits fall below nominal coverage as a descriptive quantity, not an estimate of operational failure risk. Conformal marginal coverage assumptions and small-calibration limitations remain as in the previous protocol; no per-split or subgroup guarantee is claimed.

## Decision policy

The first split is not enough to choose or discard a model. Interpret repeated signs alongside comparator strength and interval width/misses. Do not promote a sensor-advantage claim from a favorable subset or from age-only comparisons when constants disagree. Even consistent improvement would justify at most a further feasibility investigation, not novelty or physical-engine performance. Mixed results remain mixed. Do not tune this frozen audit after inspecting outcomes; later protocols inherit these data as development evidence.

Official test trajectories and test-RUL values remain unanalysed. The same 100 previously inspected simulated training units are reused, so this audit cannot provide new population evidence. Final paper scope, a distinctive contribution and relevance beyond generic unarmed subsystem maintenance remain separate research gates.
