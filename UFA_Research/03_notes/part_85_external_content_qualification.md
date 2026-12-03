# Task 7: external content qualification

3 December 2026. I checked a frozen, small UAV-SEAD pilot for an offline recording-level fault-monitoring study. The result supports conditional use of eligible recordings, not qualification of the whole dataset or precise fault-onset replication.

## What was actually acquired

The [pre-download plan](../04_data/external_qualification_v0_1/plan_before_download.json) selects six paths representing five content identities at revision `774a336a1d1d06b248927a35c2ea1f6869e9e1a4`. Selection includes a duplicate pair, a named anomaly without ranges, a Normal reference, a named anomaly with ranges and an unmapped reference. This is purposive schema coverage, not a random sample estimating dataset quality.

All six downloaded payloads match their frozen byte counts and LFS SHA256 values: 13,692,240 bytes across paths. The last download timed out on the first attempt; the identical object was retried successfully. The [failure record](../07_logs/part_85_initial_acquisition_failure.json), acquisition script and acquisition metadata preserve this history. Nothing was substituted. Raw telemetry and the parser wheel remain in ignored local storage; the repository retains their provenance and hashes.

The parser is pyulog 1.4.0, with NumPy 2.2.6 under Python 3.13. The 54,216-byte wheel has SHA256 `fbcfcf6c7e263421f9ba81755b708a2769e4d5da4ab87a7e6eba56eb55985b08`. Parser topics, strict string handling, software hash and the 256-row requirement were saved before parsing. Source interfaces are documented by the [official PX4 project](https://github.com/PX4/pyulog) and [versioned package listing](https://pypi.org/project/pyulog/1.4.0/).

## Observed content

| Pilot path role | Sensor rows | Required six fields | At least 256 finite joint rows |
| --- | ---: | --- | --- |
| Duplicate named anomaly | 9,970 | Present | Pass |
| Duplicate Uncategorized alias | 9,970 | Present | Pass |
| Named anomaly without ranges | 138 | Present | **Fail** |
| Normal reference | 14,140 | Present | Pass |
| Named anomaly with ranges | 6,276 | Present | Pass |
| Unmapped reference | 11,078 | Present | Pass |

All paths parse without a corruption flag; sensor_combined instance zero contains timestamp and three gyro and three accelerometer components. All observed sensor rows are jointly finite and timestamps strictly increase. These observations do not establish calibrated sampling, normal flight, anomaly truth or hardware interchangeability.

The two duplicate aliases are byte-for-byte identical. One carries External Position and the other Uncategorized. Both categories indicate abnormality; this is not a contradictory Normal/anomaly pair. For future selection, any Uncategorized alias quarantines the entire identity. This avoids choosing the more convenient label. It does not establish previously unknown leakage in a published experiment.

The short recording is retained as a failed content-admission example. The [original result](../04_data/external_qualification_v0_1/result.json) deliberately remains `CONTENT_GATE_INCOMPLETE_OR_FAILED`: the strict all-six gate did not pass. I did not relax the 256-row rule. Five eligible paths represent four distinct eligible identities; the duplicate pair is not two independent examples.

## Decision and limits

Task 7 is complete as a **conditional subset qualification**. The pilot establishes that the proposed sensor schema exists in several source contents and that content-level gates are necessary. It does not estimate the fraction of usable source recordings. All five pilot identities are excluded from the prospective experiment, regardless of pilot success.

The separate [task 8 protocol](../00_admin/external_recording_experiment_protocol_v1_0.md) is permitted only with per-object hash, parse, schema and sample checks and unchanged fold-admission rules. Future exclusions receive reasons and no replacements. If the remaining class or unknown-pool gates fail, the experiment stops before fitting.

UAV-SEAD's approximate regions of interest cannot supply the calibrated physical-onset interval missing in the ALFA investigation. The new target is file-level source-annotated Normal versus named anomaly. A positive result would remain evidence about this curated recording-level target, not confirmation of the earlier onset-bound result or a new aircraft capability.

The [integrity checker](../00_admin/check_external_qualification_and_design_v1_0.py) independently checks bytes, headers and manifests. Sensor quality counts still depend on the same pyulog parser; this is not an independent complete ULog implementation. No predictors, model fits or predictive metrics were produced.
