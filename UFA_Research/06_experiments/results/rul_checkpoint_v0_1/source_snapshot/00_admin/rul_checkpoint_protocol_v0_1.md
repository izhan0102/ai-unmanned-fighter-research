# FD001 cycle-100 feasibility protocol v0.1

Date: 1 December 2026. Write/freeze before first model fit or prediction evaluation. This is a small civil-maintenance learning baseline, not a novel method, an official benchmark reproduction or an unmanned-fighter capability. No Qwen weights are changed.

## Question

At the same predeclared observed age of 100 cycles, do current sensor/settings readings improve internal FD001 remaining-life prediction relative to an age-only baseline? What empirical interval coverage and widths accompany the models? Existing P31/P32 already establish conformal RUL prediction and stronger baselines; the purpose here is local feasibility and identifying obvious shortcomings before selecting a contribution.

All 100 FD001 training trajectories were previously audited and contain cycle 100. The checkpoint uses that prior knowledge; it was not chosen from prediction performance. Prior run lengths were already inspected, so this is not a pristine researcher-blinded test. No official test trajectories or test-RUL values are loaded for this experiment.

## Frozen split and data

Use only `train_FD001.txt` from the exact locally cached NASA-linked nested ZIP. Assert its recorded SHA-256 and 26-column width. Sort unit IDs; permute once with NumPy PCG64 seed 20261201. Assign 60 units to fitting, 20 to calibration and 20 to internal validation. Store explicit IDs in JSON before fitting. Units cannot occur in multiple partitions. No random cycle-row split.

Fit on all recorded cycles of fitting engines only. The uncapped supervised target is final recorded training-engine cycle minus current cycle. Completed life is used to create training/scoring labels and balancing weights; it never enters the prediction features. No RUL cap, feature selection, hyperparameter search, model refit on calibration/validation, or official test evaluation.

Calibration and validation each use exactly the observed row at cycle 100 for each assigned engine, with target final cycle minus 100. No fraction-of-lifetime endpoint selection and no future feature rows. This addresses a single retrospective observation checkpoint, not all life stages or online maintenance practice.

## Four predefined fitted baselines

1. Engine-balanced constant: weighted mean of fitting labels.
2. Age ridge: current cycle only.
3. Sensor/settings ridge: current three settings and 21 sensor values; no cycle.
4. Age plus sensor/settings ridge: current cycle plus the same 24 readings.

All are fitted on the same fitting engines and uncapped targets. Each engine has equal total fitting weight: row weight is proportional to reciprocal trajectory length, normalized so average row weight is one. This is a training-only balancing choice, not a prediction feature.

For ridge, fit weighted mean and population standard deviation on fitting rows only; replace scales below 1e-12 with one. For exactly constant columns, use their literal fitting value as the mean and scale one to avoid roundoff-induced fake variation. Center the target with the weighted fitting mean. Minimize weighted sum of squared errors plus alpha times squared standardized coefficients, alpha=1. Intercept is unpenalized. Use a direct NumPy solve; no iterative tuning. Clamp point estimates below zero to zero before calibration/scoring. Save coefficients, feature names and scaler values in JSON. No engine ID, final life, future observation, or target-derived feature.

## Intervals and metrics

For each fixed predictor, compute 20 absolute residuals from one cycle-100 row per calibration engine. Set nominal miscoverage alpha=0.1 and radius to the k-th smallest score, k=ceil((n_cal+1)*(1-alpha))=19. If k exceeds n_cal, return an infinite radius rather than silently use the largest available finite score. Use [max(0,prediction-radius), prediction+radius].

Marginal conformal coverage requires appropriate exchangeability (i.i.d. engine-level examples are sufficient) between calibration and future examples and a fixed predictor. We do not establish that assumption for physical engines or across simulator operating shifts. Twenty internal validation engines cannot substantiate a deployment guarantee or conditional life-stage guarantee. Multiple models' observed coverages are not simultaneous guarantees. The construction is standard prior art, not our invention.

Report per-engine predictions/truths/residuals, RMSE, MAE, signed bias, late-prediction count (point prediction above truth), interval-covered count, empirical coverage, average width and every interval miss. Do not equate a positive-error fraction with an operational failure probability. No NASA-score or published leaderboard comparison: checkpoint, split and uncapped targets differ from official endpoint contracts. Do not choose a winning method from validation and call the same validation confirmatory.

## Failure and continuation rules

The sensor-value feasibility hypothesis is unsupported if neither sensor-containing arm improves RMSE over the predefined age-only arm. Improvement is descriptive on one split, not significance or novelty. Any narrow coverage or wide intervals must be reported, including adverse individual cases. Do not repair/tune a frozen run after seeing validation; later changes require a new version and these results become development evidence.

If basic sensor signal exists, the next step is a literature-grounded, separately frozen question and stronger repeated grouped evaluation. If not, retain the negative result and reconsider the candidate. Success here does not select this strand as the final paper topic or solve aircraft autonomy.

Record source/code hashes, split IDs, NumPy/Python/runtime details, fit and evaluation elapsed time and whole-process peak memory when available. These are laptop observations, not airborne hardware or real-time guarantees. Preserve all fitted artifacts and outputs; raw dataset ZIPs remain local with acquisition URL and checksums.
