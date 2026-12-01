# Raw-recording clock probe

Date: 2 December 2026. Exploratory lineage check, not a predictor experiment or untouched confirmation.

Use only the public raw ULog whose exact filename is associated with top-level lap 32: `log_86_2025-8-22-12-18-38.ulg`. Read at most 8 MiB of decompressed prefix, in chunks no larger than 2 MiB. Retain prefix bytes locally with SHA-256, the member path, declared CRC/size and all bounded network request records. Do not claim whole-member CRC or archive checksum validation.

Parse only the ULog version/header, flag compatibility, definitions/subscriptions, selected software-version metadata and the first uint64 timestamp field of vehicle_status instance zero. Reject unknown incompatibility flags, unsupported timestamp layout or a prefix entering appended data. Do not interpret flight-state codes, sensor values, control commands or other operational fields. Ignore unknown message types as the documented format requires. Preserve a truncated final frame as incomplete, never fabricate it. This is a narrow probe, not a full ULog implementation.

Before access, test frame offsets/subscription matching, truncated frames, unknown flags and unexpected field layout using synthetic bytes. Freeze protocol, parser, runner, tests and source metadata. Search the parsed vehicle_status timestamps for the two already-inspected topic-32 anchors, recording every matching byte offset and whether they are adjacent within that subscription. A failure to find them within the cap is inconclusive, not proof they are absent from the full recording.

If anchors match, compare those raw integers with the topic CSV and grouped datetime literals using exact arithmetic. The ULog specification supplies the timestamp unit; the raw prefix supplies message/layout/value evidence. This can strengthen the original-unit interpretation for this case, but cannot identify the CSV export code or intent, prove every grouped channel correct, establish UTC flight dates, or verify cases whose raw recordings are absent. No automatic repair, model fitting, aircraft dynamics or novel-method claim.
