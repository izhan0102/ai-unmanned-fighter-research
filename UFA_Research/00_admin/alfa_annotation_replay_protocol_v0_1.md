# Bounded annotation-policy replay

Date: 2 December 2026. Frozen before this round's CSV acquisition or preprocessing outcomes.

## Question and selection

Can the published P41 preprocessing functions build the explicitly `no_ground_truth` ALFA sequence, and if so how many samples do they assign zero labels? Compare that output with an explicit unknown-quarantine policy. Use a normal-named control, selected by minimum total compressed CSV-member bytes among the ten previously inventoried `no_failure` folders, exact path as tie-breaker. This is a targeted artifact check, not a random study or detector-performance test.

Acquire every CSV member in these two exact folders, with a 12,000,000-byte total requested range-body cap and 1 MiB maximum individual request. Record a frozen selection/ranking before access; reject any member above 20,000,000 uncompressed bytes. Verify complete sizes, CRCs and SHA-256. Original CSV payloads stay in ignored local storage. Do not acquire additional cases because of unfavourable outcomes or alter their content.

## Reviewed code and limited execution

The already acquired, MD5/SHA-verified S35 ZIP is the sole author-code input. Extract only literal constants `TOPICS`, `LEAKY_TOPICS`, `RESIDUALS` and the three reviewed functions `read_topic`, `failure_onsets`, `build_flight` from `src/prepare_data.py`. Bind explicit NumPy, pandas, os and glob dependencies in a separate process. Do not import or execute the complete author module, its command-line entry point, any training code or any aircraft interface. Use unchanged function ASTs and record source/function hashes, dependency versions and parameters before calling them.

Run `build_flight` at the documented 10 Hz. Retain failures and warnings. Do not repair CSVs, change imputation, override labels or silently substitute cases. Save only aggregate usability, shape, column names, timestamp grid and label counts, plus derived grid/label rows. Do not publish physical feature values or interpret them as aircraft behaviour.

## Prespecified endpoints and policies

Primary endpoints per selected folder: function returns usable output or not; row count; exact grid endpoints/step; returned label histogram; onset metadata and annotation-file count. If it returns None or fails, the zero-label conversion remains unconfirmed for that input.

Policy comparison is local and explicit. Preserve the returned labels as the artifact output. For the folder explicitly named `no_ground_truth`, the audit's alternate policy marks all rows unknown and excludes them from confirmed labelled evaluation. For the normal-named control, report the artifact output without independently certifying healthy operation. Unknown status cannot be resolved from absent files or invented labels.

Report sample-grid mass `N / 10` seconds separately from timestamp span `(N - 1) / 10`. Neither is a verified normal-flight duration or the complete paper's false-alarm exposure: model windows, calibration exclusions, scores and fold eligibility are not replayed. Do not calculate AUC, F1, event rates, detection delay or any claimed score change without predictions and valid labels.

## Verification and stopping rule

Independently parse original CSV headers and canonical integer `%time` values with the standard library, reproduce which mapped topics are present, and derive the same 100,000,000-ns grid bounds using integer ceil/floor arithmetic. Recheck source CRC/SHA and saved label histograms. Preserve the first run and any failure before corrections. A confirmed artifact behaviour motivates a bounded sensitivity question; it is not proof of a published metric error, novelty or an aircraft-development result.
