# Part 38 — Trace the clock to one original recording

Date: 2 December 2026. This is source/clock verification, not model training, a new prediction method or whole-aircraft development.

## What was checked

I selected only `log_86_2025-8-22-12-18-38.ulg`, the exact raw path associated with the corrected top-level lap-32 folder. The first frozen probe read at most 8 MiB. It parsed 141,405 complete frames and 325 vehicle-status timestamps, but neither selected anchor appeared. Its timestamps cover an earlier range. That prefix result is retained as inconclusive, rather than being overwritten or presented as an absence from the full file.

I then froze a separate single-member follow-up, with expected length 145,631,608 bytes and CRC32 f1823b9b, before accessing the complete member. The local storage check passed. The source was streamed in chunks at most 2 MiB into an ignored source cache; I did not download the full 2.1-GB archive or another raw recording. The complete ZIP-member CRC passed; a separate streaming SHA-256/CRC check reproduced it. The original prefix equals the first 8 MiB of this complete member. Archive-wide MD5 remains unverified.

## Byte-level result

Both frozen anchors occur as adjacent vehicle_status instance-zero timestamps in the selected raw recording.

All 555 timestamps in the already archived topic-32 CSV equal one contiguous raw subscription sequence. This is an additional completeness check, not the original frozen two-anchor endpoint.

The independent scan reproduced 2,506,396 complete frames and 5,519 selected-topic timestamps. Matching raw byte offsets, subscription IDs and integer values are recorded in the result and verification log. A separate implementation reads frame headers and the timestamp field directly. Three synthetic tests cover correct offsets/subscriptions, incomplete final frames, unsupported flags and an unexpected timestamp layout. They do not make this narrow reader a general or independently certified ULog parser.

No sensor values, operational state codes or control commands were interpreted. Exact timestamp correspondence does not establish all other CSV columns, complete grouped/ungrouped conversion, physical-flight independence or onboard performance.

## Original unit and export interpretation

The log reports software revision `9a2a8d4d3cf3bc74956337d8da8d506073684be0`. An initial unversioned message-source path returned 404; the versioned path in the official PX4 repository at that reported revision was retrieved. Its timestamp declaration uses elapsed startup time in microseconds. I reviewed that declaration only, not operational state constants. This verifies a source declaration at the reported revision, not cryptographic attestation of installed firmware. [Pinned source](https://raw.githubusercontent.com/PX4/PX4-Autopilot/9a2a8d4d3cf3bc74956337d8da8d506073684be0/msg/versioned/VehicleStatus.msg). The archived ULog format specification independently gives microsecond units for message timestamps. [Format specification](https://docs.px4.io/main/en/dev_log/ulog_file_format).

For the verified case-32 anchors, the raw/topic step is 506,061 original timestamp units, or 0.506061 seconds according to the recorded format convention. The grouped datetime literals advance by 0.000506061 seconds when read literally as datetime seconds. Their elapsed-time representations differ by a factor of 1,000 for this sampled step. The first grouped literal's nanosecond count is three integer units below the raw timestamp; exact values and offsets remain in the earlier comparison table.

This narrows the earlier conditional finding for this one raw-backed case. It does not identify the export script, establish its intended encoding, prove every displayed time is wrong, or authorize automatic rescaling. A datetime string on 1970-01-01 is not established as the actual UTC date of a flight. Four other earlier comparisons lack their raw source in this release and remain conditional. No physical rate or model result was calculated from the ambiguous representation.

## What remains before an experiment

The next step is a documented ingestion contract that preserves original integer time units and explicitly separates elapsed time from UTC/calendar representation. Any transformed time must carry its declared unit/origin and source evidence. Test the contract against this raw-backed example while keeping unsupported source/export cases flagged. A controlled methodological comparison would still need a predefined task, proper source-level evaluation, appropriate baselines and a surviving prior-art gap; a new ingestion helper alone is not a new scientific method.

The earlier folder correction remains in force: nested and root lap-32 paths are distinct. Timestamp evidence here applies to the top-level case only. The complete data-paper methods/export provenance still require review; retrieval failures do not prove the author omitted a description. No claim of publisher error, first discovery, publication acceptance or fighter-aircraft transfer is established.

Artifacts: `00_admin/ulog_raw_clock_protocol_v0_1.md` and its freeze; separate `ulog_full_member_protocol_v0_1.md` and freeze; `04_data/ulog_raw_clock_probe_v0_1`; `04_data/ulog_full_member_v0_1`; `07_logs/part_38_raw_clock_checks.json`; pinned-source metadata S24. Raw ULog bytes remain an ignored local source dependency; URLs, exact member identity, CRC, SHA-256 and derived timestamp witnesses are tracked.
