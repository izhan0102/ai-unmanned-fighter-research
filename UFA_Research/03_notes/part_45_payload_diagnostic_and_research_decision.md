# Part 45 — Follow the mismatch and decide what the evidence permits

Date: 2 December 2026. Exploratory follow-up after the frozen Part 44 endpoint. The primary result is preserved.

## A bounded explanation of the nonmatches

Part 44 found 133 and 89 nonmatching messages, all on `/mavros/state`. Before this follow-up, I wrote a separate protocol specifying exact-envelope pairing and opaque byte-offset comparison. This was not a predeclared confirmatory discovery test.

For every one of the 222 processed messages, I found exactly one raw counterpart with the same topic, type, digest and receive timestamp. Each pair has the same payload length and equal first 12 bytes. In every pair the only differing byte positions are **17 and 18, zero based**. The original fractions remain 78,832/78,965 and 52,990/53,079, not retroactively 100% payload matches.

I did not decode these positions into aircraft state values or identify an exporter operation. Equal receive envelopes and a repeatable local byte difference support correspondence with transformed payloads in this selected topic; they do not establish why it happened, whether it was intentional, whether it is erroneous or whether a detector's result changes.

The complete diagnostic table contains all 222 pairs' timestamps, lengths, hashes and differing offsets, without publishing payload bytes. A separate checker reread the retained source payload pairs, verified the recorded hashes and offsets, and confirmed that the primary result hash stayed unchanged. It uses the same reader library, not an independent format implementation.

## A second practical observation

The connection metadata shows `/failure_status/engines` in the selected raw member as well as both cuts: declared counts are 4,044, 81 and 77 messages respectively. No label values were decoded or validated. The word `raw` therefore cannot be used as evidence that this released member is annotation-free. A future predictive study would need an explicit label/predictor separation and verified label semantics; I have not fitted a model using these messages.

## What is now useful for the paper

I now have a reproducible case containing all of the following:

- A name-level candidate upgraded to strong message-content correspondence.
- Two nonoverlapping cuts from the same released recording, separating shared-source evidence from exact duplicate-sample evidence.
- An imperfect primary match result preserved rather than rounded into a success claim.
- A subsequent byte-level diagnostic that localises every mismatch without inventing its cause.
- A retained figure, exact timing data, per-message fingerprints, checksums and reproducible scripts.

This could become a worked example in the paper's data/provenance or evaluation-methods section. It is substantive evidence, but I cannot yet call it an original research contribution: this audit has not been shown to fill an unaddressed literature gap or alter a scientific conclusion.

## Research decision: do not start an unsupported detector benchmark

Only one source recording has content evidence here. Holding out cut 2 while training on cut 1 would separate exact sequence files and inspected messages, but would not hold out their shared released recording. Holding out that entire source leaves no separate verified source in this case for training. Therefore this case cannot by itself measure generalisation to unseen recordings.

The next substantial experiment needs multiple verified source groups and a clear, inspectable comparison. The two closest papers' exact partitions have not been obtained through the bounded searches already recorded. I will not invent those assignments or present a new split as their reproduction. A transparent reproduction of an existing method would be a different claim from a discovery.

Before further large downloads or fitting, I need to choose between an inspectable published benchmark and an explicitly new, narrowly scoped evaluation study, then establish that its question is not already answered. More standard checks or a larger local LLM would not resolve that contribution question. The clock audit and this case remain supporting evidence, rather than being stitched into a claimed integrated unmanned aircraft.

No fighter, flight-control, targeting, recovery or operational autonomy capability is established. This work is retrospective analysis of public unarmed-UAV recordings. No model weights were trained or changed.

## Evidence paths

- Protocol: `00_admin/alfa_payload_followup_protocol_v0_1.md`.
- Script and saved configuration: `06_experiments/alfa_payload_difference_followup_v0_1.py` and `06_experiments/results/alfa_payload_followup_v0_1/config_before_followup.json`.
- Complete pair table and aggregate: `06_experiments/results/alfa_payload_followup_v0_1/`.
- Direct source-pair checks: `00_admin/check_alfa_payload_followup_v0_1.py` and `07_logs/part_45_payload_checks.json`.
- Primary endpoint and limitations: `03_notes/part_44_verified_content_correspondence_case.md`.
