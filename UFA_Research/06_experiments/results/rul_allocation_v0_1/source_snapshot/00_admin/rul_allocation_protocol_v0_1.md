# Frozen allocation experiment, version 0.1

Date: 1 December 2026. Post-result development study, informed by Parts 29–31. Not a blinded registration or untouched confirmation.

Question: under a fixed 100-engine source budget, how do fitting/calibration allocation changes affect error, coverage and width? I compare fit/calibration/validation counts 60/20/20, 40/40/20 and 20/60/20. This jointly changes fitting and calibration data; it does not isolate a pure effect of calibration size. No optimal allocation will be selected as a confirmed repair from these same outcomes.

Retain seeds 20261202–20261211. For each seed regenerate NumPy PCG64 permutation of unit IDs 1–100. Validation is positions 80:100 in every allocation. Fitting uses the first 80-n positions, calibration the next n up to position 80. Sort IDs before fitting. This exactly retains the earlier n=20 split and expands calibration only by moving predefined engines from fitting. Serialize all 30 allocations before fits; no outcome-based membership changes.

Retain all five previous arms, original features, all-cycle engine-balanced fitting (except checkpoint constant), penalty 1, fit-only standardisation, nonnegative prediction, cycle-100 uncapped remaining-life labels, absolute-error split-conformal scores and nominal 90% rule. Calibration ranks are 19/20, 37/40 and 55/60, computed by ceil((n+1)*0.9). No Qwen update or official-test access. Known source training engine lifetimes have already been inspected.

Report all 150 fits and all calibration/validation predictions, RMSE, MAE, bias, coverage, interval width, calibration radius, paired differences versus n=20 within each arm/seed, minimum coverage, and number of splits below 90%. Report mean per-split RMSE, not pooled RMSE. Plot the combined arm and both constant baselines with all seed values. Preserve losses. Same 87 unique validation units recur; 200 appearances per allocation/arm are not independent, nor are 600 across allocations. No p-values or population confidence intervals from those appearances. No novel estimator, aircraft transfer or guarantee is established by this experiment.

Verification: 3 allocation/rank tests and 8 retained core tests before fitting; independent augmented-least-squares refits, all predictions/metrics/radii, aggregates and paired differences; n=20 metrics must reproduce all 50 prior groups. Verify frozen live/snapshot hashes and visually inspect plots. Source loader remains hash checked and limited to train_FD001.txt.
