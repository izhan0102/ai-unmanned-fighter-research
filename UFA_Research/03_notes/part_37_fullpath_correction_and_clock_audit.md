# Part 37 — Corrected folder identity and bounded clock/schema audit

Date: 2 December 2026. This batch began on 1 December; frozen acquisition inputs retain that date. This report corrects Part 36 and records exploratory content checks. It is not a predictor experiment or aircraft capability result.

## Correction to the previous mapping

My previous parser used a numeric lap ID as its key. It combined `lap_005/lap_032` with the separate top-level `lap_032`. The separately implemented checker also used the final lap number and shared that semantic mistake. Agreement between those implementations did not establish correct folder identity.

I retract the Part 36 mixed-source lap-32 claim, its 115/1/4 status breakdown, and the resulting 13-component graph. Original code, outputs and figure remain as superseded evidence. The original report is preserved in `07_logs/superseded/part_36_report_original.md`; the live old report carries a correction notice. A regression test now explicitly separates the complete paths.

The corrected map has **121 exact folders: 120 top-level and one nested**. Each exact folder names one source prefix. Among top-level folders, **116** have a matching raw ULog path and four (117–120) do not. The nested folder names log 84; root `lap_032` names log 86. The nested set is retained separately and is not assigned to a grouped CSV by its final number. There are 14 named source prefixes and 13 raw paths; neither count proves physical-flight independence.

## Targeted content checks

I froze selection and code before acquiring complete `vehicle_status_0.csv` members from the two exact lap-32 paths and laps 117–120, plus at most 512 KiB per grouped file numbered 1, 32, 117–120. The increased prefix cap follows the incomplete 32-KiB headers and is explicitly adaptive, not untouched confirmation. No alternative files were substituted.

All 12 acquisitions succeeded. Six complete topic members passed CRC/hash checks. Their 3,059 rows each have 39 columns and increasing integer timestamps. Root lap 32 has 555 rows; the nested set has 501. Their bytes and timestamp ranges differ. This confirms distinct file identity, not physical lineage or complete numerical correspondence to grouped data.

The sampled grouped headers have 3,003 columns for files 1 and 32, and 3,041 for 117–120, without exact duplicate names. Two complete data rows per sample match the header width. This is not validation of every row or all grouped files. Partial grouped members cannot receive a whole-member CRC check. Small topic originals are retained with source metadata; grouped prefixes remain in an ignored local cache with hashes.

## Conditional time-base finding

Grouped main timestamps are datetime strings on 1970-01-01; topic timestamps are integers. PX4's current ULog specification gives message timestamp units as microseconds; VehicleStatus documentation describes elapsed time after startup. I archived and reviewed only the timestamp sections. Their exact applicability to this release's firmware and export transformation is not established. [ULog specification](https://docs.px4.io/main/en/dev_log/ulog_file_format), [VehicleStatus definition](https://docs.px4.io/main/en/msg_docs/VehicleStatus).

For the first two timestamps in five selected pairs, the exact results are:

| Grouped ID | Topic step IF microseconds, seconds | Displayed datetime step, seconds |
|---|---:|---:|
| 32 | 0.506061 | 0.000506061 |
| 117 | 0.505973 | 0.000505974 |
| 118 | 0.506217 | 0.000506217 |
| 119 | 0.506026 | 0.000506026 |
| 120 | 0.506206 | 0.000506206 |

If the exported topic integers retain the original microsecond convention, displayed datetime elapsed seconds are approximately 1/1000 of topic elapsed seconds in these comparisons. For case 32, the first literal's nanosecond count is numerically three units below the topic integer. The full decimal calculations retain these small offsets and the one-unit first-step difference in case 117.

This suggests a representation/unit ambiguity worth tracing. It does not establish the conversion code, intended time basis, actual flight dates or a publisher error. I did not automatically rescale data, calculate aircraft dynamics or declare a defect. Only two grouped time points per case were compared. Physical rates calculated without a justified export contract could be wrong under the stated hypothesis; the export provenance must be resolved before making that claim definitive.

The processed topic samples for 117–120 do not supply the missing raw recording. Their timestamp ordering alone cannot establish distinct physical flights or a verified common clock origin.

## Verification and next decision

A separate token-based checker verifies all 121 full-path rows. Two regression tests pass, including the missed nested-path collision. A separate content checker verifies six topic CRCs, six prefix hashes, inspected CSV widths, 3,059 topic timestamps, five exact decimal comparisons and frozen/source-document hashes. The corrected figure was visually inspected. These checks establish arithmetic and byte consistency, not physical/export assumptions.

Next, trace the timestamp/export provenance using source documentation or a raw recording actually present. Define a unit-preserving ingestion contract with explicit failure rules before an offline performance experiment. Missing raw data cannot be reconstructed from other recordings. The full data-paper methods and closest prior provenance work still need review before an originality claim.

This remains a bounded civil telemetry study motivated by unmanned-aircraft research. No model was fitted, performance improvement demonstrated or whole-aircraft system implemented.

Artifacts: `04_data/idfds_fullpath_provenance_v0_2`; `04_data/idfds_content_audit_v0_1`; `07_logs/part_37_fullpath_checks.json`; `07_logs/part_37_content_checks.json`; clock-source snapshots S22/S23; `05_figures/idfds_content_audit_v0_1`.
