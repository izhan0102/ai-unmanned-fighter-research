# Part 39 — Clock contract, validation, sensitivity and contribution review

Date: 2 December 2026. The four follow-up steps after the raw-clock trace are complete within the bounded scope below. This is development verification on a known civil telemetry case, not an independent new-flight benchmark or a final paper compilation.

## Implemented contract

The offline helper accepts canonical unsigned decimal timestamp text with explicit microsecond units, system-start origin, representation, source-member identity and source SHA-256. The declaration must agree with the supplied reference. It preserves original ticks and uses exact Python integers for a nanosecond view, avoiding int64 overflow and float rounding. Elapsed seconds and interval rates use exact fractions.

For this study the reference is constructed from the separately verified raw-log timestamp block and lineage-check hash. The entire 555-point sequence is bound to a digest derived from that raw block. A changed tick is therefore rejected even if units and source labels remain unchanged. The helper does not authenticate arbitrary supplied references: fabricated reference metadata is outside its guarantee. Its optional unbound mode checks declarations/order but must not be described as verified source lineage. Actual study validation uses the bound mode.

The narrow contract intentionally does not infer unit/origin from numerical appearance, turn a 1970-looking string into UTC, sort a reset clock, silently repair a grouped export, authorize commands or connect to an aircraft. A new source needs its own justified reference and lineage evidence.

## Source-backed and negative validation

All 555 original topic-32 timestamps were accepted, preserved exactly, and converted to exact integer nanoseconds. Nine unit tests cover exact duration/rate, unit/origin/representation conflicts, naive datetime and invalid numeric forms, reset/duplicate clocks, source mismatch/missing metadata, uint64 boundaries, evidence formatting and payload binding. The same nine tests were rerun during verification; reruns are not additional distinct tests.

Eight fixed negative controls were all rejected with their expected reasons:

| Control | Result |
|---|---|
| Declare raw microsecond values as nanoseconds | Unit conflict |
| Declare system-start clock as UTC | Origin conflict |
| Feed actual grouped datetime strings to the raw-clock contract | Noncanonical integer representation |
| Change one tick while retaining correct metadata | Bound timestamp payload mismatch |
| Duplicate a timestamp | Nonincreasing clock |
| Insert a clock reset | Nonincreasing/reset clock |
| Omit origin | Missing declaration |
| Substitute another source identity | Source conflict |

These are authored implementation cases, not a measured prevalence of real operator mistakes or a population safety rate. Accepting this known case and rejecting these controls does not demonstrate unrestricted parsing, safe flight or performance on new recordings.

## Quantified time-interpretation effect

I separately acquired the complete already sampled grouped-32 member, verified its full member CRC/SHA, and inspected every row width and main timestamp. It has 555 rows and 3,003 columns. Only timestamp fields were analysed. No numerical feature, flight-state code or prediction target was fitted or interpreted.

| Same segment, different interpretation | Elapsed seconds | Mean timestamp interval rate, intervals/s |
|---|---:|---:|
| Raw-backed microseconds | 280.324 | 500/253 = approximately 1.976285 |
| Actual grouped datetime literal spacing | 0.280324 | 500000/253 = approximately 1976.284585 |
| Controlled interpretation of the raw ticks as nanoseconds | 0.280324 | 500000/253 = approximately 1976.284585 |

There are 554 intervals between 555 timestamps. Duration differs by exactly 1/1000 and interval rate by exactly 1000. The controlled case is a deterministic sensitivity calculation, not another physical recording. All three columns reuse the same source case and are not independent samples. “Rate” here means timestamp intervals per elapsed second, not measured sensor bandwidth or aircraft dynamics.

For this raw-backed topic, units follow the recorded ULog format and the message source at the log-reported revision. The grouped main datetime representation has a different literal spacing. The export script and intended representation remain unverified; this is not a declaration of an author error, actual 1970 flight dates, or a blanket repair rule for every file. The contract therefore accepts the justified raw clock and refuses unresolved datetime input rather than applying an implicit scale change.

## Independent checks and reproducibility

The study protocol, helper, tests, runner and source/evidence inputs were frozen before execution. A separate checker reproduced all 555 canonical rows, all 555 complete grouped row widths, three scenario metric rows and eight control results. Integer/decimal arithmetic verified the exact ratios. Source-member CRC/SHA, bound payload digest and frozen input hashes were checked. Two scientific figures—raw identity and complete-series sensitivity—were visually inspected and include numeric plot data and provenance hashes. Prior failed/inconclusive probes remain archived.

Full raw and grouped source files remain local ignored dependencies with exact paths/member names, links, sizes, CRCs and SHA-256. Derived data and source metadata are tracked. This uses inspectable public source data; archive-wide MD5, physical-clock calibration and all-channel numerical lineage are not claimed verified. No new pretrained model or software runtime was installed.

## Contribution/readiness review

This is a concrete, reproducible time-representation finding for one source-backed case and a tested narrow ingestion policy. It could support a careful data-quality case study. It is not yet evidence for a novel method or a paper about developing a complete unmanned fighter.

Unit-aware quantities and conversions already exist, as illustrated by the official [Pint tutorial](https://pint.readthedocs.io/en/stable/getting/tutorial.html). I reviewed the relevant primary documentation sections through the web tool; local HTML acquisition returned HTTP 403, which is recorded rather than presented as a saved snapshot. Pint was not installed or benchmarked. Earlier P37 screening already flags UAV feature-provenance/evaluation work. Typed declarations, integer conversion, hashing and source checks should not be promoted as newly invented techniques. This targeted review does not establish field-wide novelty.

The next research gate requires the full data-paper/export description, a broader predeclared set of independently justified source cases, and a measurable consequence on a defined offline research task. Any method changes must disclose the known development case. New-record generalization, all-column correspondence, operational usefulness, onboard timing and physical aircraft capability remain untested. Compilation and publication-readiness claims remain deferred.

## Five-step completion record

1. Raw-clock trace: original two anchors and an additional complete 555-timestamp sequence checked against the CRC/SHA-verified source.
2. Ingestion contract: implemented and documented with exact units/origin and source binding.
3. Validation: nine unit tests, one 555-point raw-backed case and eight fixed negative controls checked.
4. Sensitivity: complete grouped member analysed; exact duration/rate effects and graphs saved.
5. Evidence/contribution review: supported claims, established prior techniques and unresolved publication/aircraft limits documented; artifacts prepared for Git publication.

Artifacts: `06_experiments/elapsed_clock_contract_v0_1.py`; `06_experiments/results/elapsed_clock_study_v0_1`; `04_data/clock_study_source_v0_1`; `07_logs/part_39_clock_study_checks.json`; `07_logs/part_39_prior_art_scope.json`; `05_figures/elapsed_clock_study_v0_1`.
