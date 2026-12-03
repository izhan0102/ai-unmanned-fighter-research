# Task 9: external recording-level experiment

4 December 2026. I completed the frozen UAV-SEAD comparison with nine real statistical fits, two separate synthetic solver fixtures and no model or feature search. Treating unannotated training recordings as Normal reduced held-out average precision relative to the control matching added negative class mass. This is a descriptive negative result for the curated cohort and fixed model.

## Acquisition and admission

All 113 frozen payloads were acquired at the pinned revision, with 402,457,385 bytes verified against the pre-outcome sizes and LFS SHA256 values. No transport failure was recorded in this acquisition. Default Windows certificate validation was used. Raw logs remain in ignored local storage; source paths and verified hashes are preserved in the [acquisition record](../04_data/external_recording_execution_v1_0/acquisition.json).

The source is UAV-SEAD by Aykut Kabaoglu and Sanem Sariel: [paper](https://arxiv.org/abs/2602.13900), [pinned dataset tree](https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset/tree/774a336a1d1d06b248927a35c2ea1f6869e9e1a4). This execution uses the earlier source/annotation review; it does not claim a new full-paper reading. Dataset attribution and the distinction between its CC BY 4.0 terms and the annotation-tool code licence remain in the source audit.

Six recordings failed the unchanged requirement of at least 256 simultaneous finite sensor rows. Their counts are 158 (Normal), 151, 116 and 136 (named anomaly), and 23 and 80 (unannotated). All belong to fold 2. They were excluded without replacement; no fold, seed or threshold changed. The [admission ledger](../04_data/external_recording_execution_v1_0/content_admission.json) preserves each identity and reason.

The admitted cohort has 107 identities: **43 Normal, 21 named anomaly and 43 entirely unannotated**. Only the 64 source-labelled recordings supply evaluation truth. All three test folds retain at least two examples of both classes, and every training fold retains both classes plus eligible unannotated data. There are 75 admitted calendar-date components, including 46 with labelled data. Dates remain dependence proxies, not verified independent flights or vehicles.

| Fold | Test Normal / anomaly | Labelled training Normal / anomaly | Added unannotated training |
| --- | ---: | ---: | ---: |
| 0 | 15 / 8 | 28 / 13 | 31 |
| 1 | 15 / 8 | 28 / 13 | 24 |
| 2 | 13 / 5 | 30 / 16 | 31 |

I used the eight frozen whole-recording gyro/acceleration magnitude summaries. Each fold's medians, means and scales were fitted on its labelled training records only and shared across Q, U and W. Ridge lambda remained one. Q uses labelled training; U adds unannotated records as assumed negatives; W uses labelled training with negative weights matching U's negative class mass. No Qwen or other LLM weights were trained or changed.

## Held-out results

| Fold | AP Q | AP U | AP W | AP U minus W, percentage points |
| --- | ---: | ---: | ---: | ---: |
| 0 | 0.793750 | 0.677831 | 0.789583 | -11.175214 |
| 1 | 0.764656 | 0.749542 | 0.771601 | -2.205850 |
| 2 | 0.498217 | 0.464884 | 0.485490 | -2.060606 |

The primary equal-fold mean AP(U)-AP(W) is **-0.05147223147223142**, or **-5.147223 percentage points**. AP(U)-AP(Q) averages -5.478873 points; AP(W)-AP(Q) averages -0.331650 points. Differences are absolute percentage points, not relative percent changes.

Mean AUC(U)-AUC(W) is -1.666667 points, but its fold differences are -8.333333, +3.333333 and zero. AP's negative fold consistency does not imply every metric consistently worsens. Constant-score AP references are 8/23, 8/23 and 5/18. Pooled cross-fit scores, saved as descriptive secondary results, are not the primary equal-fold statistic or a single deployment model.

![External recording results](../05_figures/external_recording_experiment_v1_0/external_recording_results.png)

## Declared group sensitivity

All 49 prespecified selected labelled date components were deleted from evaluation, one at a time, without refitting. Every three-fold view remains defined. Mean AP(U)-AP(W) ranges from **-9.271862 to -2.946216 percentage points**; none reaches zero. Three selected groups have no admitted labelled recordings, so deleting them repeats the baseline mean. There are 46 nonempty deletion views, not 49 independent replications.

The frozen descriptive consistent-harm rule passes for **AP on this cohort**: all three fold differences and every required deletion mean are negative. This is not a population hypothesis test, a practical operational harm estimate or proof that adding any unannotated data always worsens detection. Group-deletion views are dependent and do not provide a confidence interval.

## Verification

The [execution configuration](../06_experiments/results/external_recording_experiment_v1_0/config_before_features.json) records code, parser and input hashes before features. Hand-derived tied-score AP/AUC and weighted intercept/slope objective fixtures pass before the nine real fits.

The [separate checker](../00_admin/check_external_recording_experiment_v1_0.py) performs no model fits. It rehashes all 113 payloads; recomputes all 107 feature vectors using separate scalar magnitude, quantile and median arithmetic over 2,007,513 jointly finite sensor rows; checks admission, memberships, date separation, training-only preprocessing and class weights; reconstructs predictions; and verifies objective gradients. It calculates AP using exact Fraction tie-block sums and AUC through positive/negative pair comparisons, independently of the execution metric routine. All fold, macro, pooled and 49 deletion calculations agree.

Maximum feature disagreement is 1.78e-15; maximum prediction disagreement is 1.11e-16; maximum separately calculated normal-equation residual is 1.74e-16. U/W total and positive masses match in every fold. The [check report](../07_logs/part_87_external_execution_checks.json) is saved. These are separate arithmetic checks using the same pyulog format parser, not independent researcher replication or confirmation of physical anomaly truth.

## Research decision

This closes the frozen nine-fit branch. I retain the negative outcome and do not tune a stronger model, redraw the cohort or change the features to recover a positive score. There is no evidence here for recommending the assumed-negative inclusion policy.

The earlier ALFA study had a small positive mean AP effect dominated by one group and a sign reversal under deletion. The external study now has a negative AP effect under different recording-level labels, predictors and grouping. These are two different observational case studies: the second is not a quantitative replication of the first or a test of exact onset bounds. Together they warn against promoting the earlier positive average into a general recommendation. They do not identify whether latent anomalies, operating conditions or hardware differences caused the external result.

The current paper can support a carefully bounded empirical account of annotation-policy sensitivity, class-mass controls, group dependence and reporting limits. A novel-method claim remains unsupported; publication priority is not established. Approximate labels, selected file sizes, admission exclusions, date-based grouping, small labelled samples, eight coarse predictors and no physical onset calibration remain material limitations. This work does not demonstrate an aircraft controller, fighter capability or a complete aircraft design.

The next compilation gate is to reconcile the literature, both case studies, claim scope, tables and reproducibility artifacts into one evidence outline. Compilation must preserve the negative finding and the unmet novelty and timing conditions. It should not turn this offline study into a claim that the original aircraft-development goal has been achieved.
