# Frozen external recording policy experiment

Version 1.0, 3 December 2026. Task 8 freezes a bounded, separate UAV-SEAD recording-level study. ALFA outcomes, external annotations, metadata and six schema-only pilot paths have been inspected. External model fits, predictor aggregates and predictive metrics have not. This is an adaptive external extension; it is not an outcome-blind original hypothesis, ALFA model transfer, physical-onset replication or aircraft development.

## Question and unit

For the fixed admitted recordings, does assigning entirely unannotated training recordings to the negative class change held-out ranking beyond a control matching the added negative training mass? Do fold and recording-group sensitivity prevent a general benefit claim?

The unit is one distinct raw ULog content identity. The target is source-annotated Normal versus source-annotated named anomaly at recording level. A named-anomaly log may contain long normal portions. The labels do not identify every row's physical health or exact onset. Approximate regions of interest are not converted into point labels or timing bounds.

## Pinned source and metadata eligibility

Use UAV-SEAD revision 774a336a1d1d06b248927a35c2ea1f6869e9e1a4, the saved mapping and complete raw tree. Group all raw aliases by LFS SHA256 before label handling or splitting. Preserve their full keys and annotation states. Admit only positive-size LFS objects of at most 8 MiB with consistent alias sizes. Exclude all five schema-pilot identities from every experimental arm.

For each content identity, union the classes of all annotated aliases. Normal-only supplies label zero; one or more of Mechanical, External Position, Global Position and Altitude supplies label one. Any Uncategorized annotation quarantines the entire identity, including its otherwise named-anomaly alias. Quarantine any Normal/anomaly conflict, unfamiliar class, malformed metadata or missing/empty content. An alias with no annotation does not create a new unknown example if its content has an annotated alias. Only identities with no mapping entry on any alias enter the unannotated training pool. They never supply evaluation labels.

## Groups and resource-bounded cohort

Extract every valid full calendar date from every alias key, including unpadded month/day and nested paths. Link all dates associated with the same identity into connected components. All identities sharing a component stay together. Exclude identities with no recoverable full date. This conservative rule may join different physical events; it is a proxy for dependence, not proof of independent flights or vehicles. Annotation-save timestamps and parser boot times are not flight IDs.

Use SHA256 of the fixed seed `uav-sead-recording-policy-v1-2026-12-03`, role and identity for the candidate order. Select at most 120 labelled identities, with a 256 MiB labelled byte budget and at most 12 per date component. Separately select at most 60 entirely unannotated identities, with a 128 MiB budget and at most 6 per component. Skip an object only for the written metadata/budget/component rules. Preserve the complete candidate and exclusion ledger. No redraw, replacement after content failures or result-based rebalancing is permitted. Class prevalence and resource selection define a curated cohort; AP will not represent deployment precision.

Freeze three folds using labelled group counts before any feature/model outcome. Sort groups by decreasing selected labelled size, then decreasing positive count, then SHA256 seed/group key. Place each whole group into the fold minimizing the sum of squared proposed class fractions, breaking ties by total fold size then index. Assign groups containing only selected unannotated data by seed/group hash modulo three. An unknown recording may enter a training arm only when its group is outside the held-out fold. Require at least two labelled positives and two labelled negatives per test fold before fitting. Training needs both classes and at least one eligible unknown recording in every fold; otherwise stop the proposed comparison, without a new seed or substitute cohort.

## Content admission and eight fixed predictors

Later acquisition must match frozen size and LFS SHA256. Transport failures may retry the identical source; hash mismatch or wrong payload stops the run. Use pyulog 1.4.0, NumPy 2.2.6 and Python 3.13 in isolated local paths. Read sensor_combined instance zero only for predictors. Require a valid ULog, no parser corruption flag, timestamp and all three gyro_rad and accelerometer_m_s2 components. Require strictly increasing timestamps and at least 256 simultaneous finite rows. The short pilot with 138 rows remains excluded; the rule is not relaxed.

Reject files failing content criteria before fitting and record the reason regardless of class. Do not replace them. Recheck fold class counts, class-mass feasibility and unknown training availability after these exclusions. If these gates fail, stop before every real fit. The resulting eligibility restriction is part of the reported target population and may bias it toward particular recording lengths or hardware.

Cast the six vector components to float64, retain only rows where all six are finite, and compute gyro magnitude and acceleration magnitude. For each magnitude use median, interquartile range, median absolute deviation from its median, and 95th percentile absolute deviation from its median. NumPy quantiles use method='linear'. These eight recording summaries are rotation-invariant with respect to vector coordinates; calibration, operating conditions and hardware differences remain. Do not subtract a guessed gravity vector or infer physical faults from the magnitude alone. Any nonfinite final feature vector is a content-admission failure.

Use the whole logged recording consistently with its file label. No interpolation, armed-state filtering, window-label copying, frequency feature, duration, date, filename, device ID, annotation range, class or note enters the predictors. Row counts, timestamps and hardware differences may be recorded for quality assessment, but cannot be added as predictors after viewing results. No feature family or hyperparameter search is planned. Predictor extraction can be unsuitable for some position anomalies; preserve a weak or null outcome.

## Fixed fits and controls

Reuse the reviewed weighted-ridge implementation with eight predictors, lambda=1 and an unpenalized intercept. Fit medians, means and scales on labelled training recordings only and freeze them across arms. Each recording contributes one row and unit base weight, irrespective of log length.

- Q trains on labelled recordings only.
- U adds training-group entirely unannotated recordings, assigns them zero and uses unit weights. This is an explicit assumption, not a healthy-label discovery.
- W uses labelled recordings only, with positive weight one and negative weight (n0+m)/n0, where n0 is labelled training negatives and m is the eligible U addition. Its total and positive class mass match U.

All arms minimize weighted squared error divided by twice total weight plus half the squared coefficient norm. Exactly three folds times three arms gives nine real fits if all pre-fit gates pass. No ALFA parameters or scores transfer. Tiny synthetic solver checks, if needed, are reported separately and do not count as external evidence.

## Endpoints and interpretation fixed before results

Primary endpoint is the equal-fold mean of the three held-out AP(U)-AP(W) differences. Report every fold, not just the mean. AP uses non-interpolated tie-block scoring. Also report AP(U)-AP(Q), AP(W)-AP(Q), macro AUC differences, a constant-score AP prevalence reference and all held-out scores. Pooled scores across fitted folds are descriptive secondary results.

Delete each selected labelled date component from the evaluation aggregate once without refitting and recompute the AP difference within each original fold. Average over the same three folds only when each still has positives and negatives. If a deletion makes a fold ineligible, report the stress view as unavailable rather than dropping that fold. Do not treat deletion views or correlated logs as independent experiments. No row bootstrap, population confidence interval, significance test, post-selected alarm threshold or causal detection-delay claim is planned.

A positive mean alone cannot support a consistent-benefit statement. For a descriptive consistency statement require all three fold differences strictly positive, every planned group-deletion view defined and its mean strictly positive. An opposite fold, sign reversal or undefined required stress view prevents that statement. Apply the symmetric rule to consistent harm; otherwise report mixed or unidentified direction. These zero-margin rules do not define a practically meaningful gain or publication-worthy discovery. No positive outcome establishes novelty.

## Checks and stopping

Before fitting verify pinned inputs, admission outcomes, exact identity/date separation, the eight-column schema, training-only preprocessing and all arm memberships. Check hand-derived tie-metric and weighted-objective fixtures. After fitting, verify class-mass matching, finite parameters, normal-equation residuals, saved-parameter predictions and separately implemented AP/AUC. Save all parameters, eight-column features, manifests, exclusions, weights, predictions, runtime and environment. Large source logs stay local with acquisition hashes and attribution.

Stop after the nine fits and declared checks. A failure, weak outcome or negative result must not trigger stronger models, altered labels, a new seed, new features, longer onset bands or a better-looking subset. Any material protocol change must be versioned before new predictive outcomes and explain what has already been inspected. Task 9, acquisition of the experimental cohort, feature extraction and all real fits remain unexecuted when this protocol is frozen.
