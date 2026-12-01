# IDF_DS provenance probe, version 0.1

Date: 1 December 2026. This is a source-metadata probe, not an accuracy experiment. It is saved before inspecting new numerical telemetry prefixes.

Question: do released identifiers or time fields support mapping processed laps to source recordings? Inspect the second small Speedybee README and prefixes of Pixhawk grouped files numbered 1, 2, 60, 61, 117 and 120 (where present). IDs are selected by position and adjacency, not outcomes. Retain missing selections. Use existing source-record metadata, archive names and declared CRCs; complete archive checksums remain unverified.

Acquire at most 32 KiB of decompressed prefix per selected CSV. Record column names and only the first two rows' fields whose names explicitly mention time, date, source, log, flight or lap. Other numerical telemetry values may be present in the downloaded prefix, but are not analysed as features or outcomes. Cache original prefixes locally with SHA-256 and retain derived evidence in the research archive. Do not select a target, fit a predictor, inspect errors or claim the test data are numerically untouched after access. Partial CSV prefixes do not permit whole-member CRC verification.

Existing raw-log filenames are evidence of filenames, not verified UTC acquisition times. Do not infer source identity solely from similar sensor readings, contiguous file names or overlapping/reset clocks. A mapping is verified only with explicit documented source IDs or independently traceable recording metadata. If unsupported, report an unresolved mapping rather than manufacture flight groups. The six-file probe cannot verify independence across the full corpus.

Read only public files with bounded Range requests, strict returned-byte checks and local caching. Refuse overwrite of saved results. Archive request hashes/failures. Source documents may inform a revised later audit, but these selected inputs and observed failures must remain visible.
