# Separate full-member follow-up to the prefix clock probe

Date: 2 December 2026. The frozen 8-MiB probe is complete and retained: its 325 vehicle_status timestamps cover an earlier range and do not include the two CSV anchors. That absence is inconclusive. This separate exploratory follow-up increases access to one exact member, not the full archive or additional recordings.

Acquire only `Holybro Pixhawk/rawdata/log_86_2025-8-22-12-18-38.ulg`, with the already observed expected length 145,631,608 bytes and CRC32 f1823b9b. Check sufficient local storage first; stream decompressed chunks no larger than 2 MiB to an ignored local source file, with a running SHA-256. Require exact declared size and complete ZIP-member CRC verification; retain failures/partial files without claiming success. Archive-wide MD5 remains unverified.

Use the unchanged narrow timestamp parser and the same vehicle_status instance-zero subscription, definition and already-inspected two anchors. Do not inspect operational state codes, control commands or sensor values, select another source or modify timestamps. Record matching raw byte offsets, complete/partial frame status, version metadata and whether the anchors are adjacent. If absent, report absence for this member; do not fabricate or search unrelated recordings for a match.

Verify source integrity with a separate streaming CRC/SHA pass and check raw witness frame bytes independently. The raw values can confirm or refute whether the selected topic integers are original logged timestamps. Original ULog units come from the archived format specification. The CSV export code/intent and other records/channels remain separate questions; no automatic repair, prediction accuracy, aircraft capability or novelty claim follows.
