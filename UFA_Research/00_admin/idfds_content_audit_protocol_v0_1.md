# IDF_DS targeted schema/content audit

Date: 1 December 2026. Exploratory follow-up after Part 36. The previous numeric-ID mapping collapsed a nested folder and is being superseded with complete relative paths. This is a source-quality audit, not a blinded predictor test.

Select the complete `vehicle_status_0.csv` member from each exact folder: `lap_032`, `lap_005/lap_032`, and `lap_117` through `lap_120`. Require a unique path and a member smaller than 2 MiB; do not substitute a different member on failure. Preserve original bytes and CRC verification. Analyse headers, row counts and timestamp fields only; do not fit models or interpret operational flight-state codes. Retain all six cases, including failures.

For grouped CSVs numbered 1, 32, 117, 118, 119 and 120, acquire at most 512 KiB of decompressed prefix per file. The increased, fixed cap follows the failed 32-KiB header probe and is not an untouched confirmation. Capture the first complete header and up to two complete data rows if available; retain original prefix hashes locally, derive only schema/time-field metadata. Do not increase the cap again in this batch or silently repair malformed columns, missing values, duplicate names or time units. Partial members cannot pass a whole-member CRC check.

Check explicit source identifiers if present, compare timestamp fields only where names and values support a literal comparison, and state when unit/frame semantics remain unknown. Matching timestamps alone do not prove numeric correspondence, common physical flights or independence. A missing raw source cannot be reconstructed from other recordings. No flight controller, navigation method, energy optimization, fault labelling or aircraft simulator is implemented.

Freeze selection, cap and code hashes before access. Use cached bounded HTTP Range requests with exact returned ranges. Do not download entire 2.7-GB archives. Preserve prior results and document corrections; content acquisition success is distinct from successful physical provenance verification.
