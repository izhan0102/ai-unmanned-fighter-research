# ALFA content-correspondence protocol

Date: 2 December 2026. Frozen before member acquisition or message inspection.

## Question and selection

I will test whether the two processed bag members with the shared `2018-07-18-15-53-31` name key contain messages present in their candidate raw recording. This is the same example identified in Part 43, chosen without inspecting message outcomes. It is one source case with two cuts, not a random sample or an independent-flight benchmark.

Inputs are the archived S27 registry, processed/raw ZIP directories and Part 43 correspondence. Selected members are the raw `carbonZ_2018-07-18-15-53-31.bag` and the `_1_engine_failure.bag` and `_2_engine_failure.bag` processed members. No alternative case will silently replace a failed or negative outcome.

## Acquisition and scope

I will acquire these three complete members using strict HTTP ranges and ZIP streaming. Total requested range bodies are capped at 32,000,000 bytes and each request at 1 MiB. Each member must be under 200,000,000 uncompressed bytes; its complete CRC and size will be checked, with a new SHA-256 recorded. Full archives and their MD5s will remain unverified. Source members stay in ignored local storage, with paths/hashes in the research archive.

I will use a pinned, recorded read-only rosbag library, recording dependencies. No ROS installation, aircraft connection, model training or flight control is involved. Payloads will be hashed, not interpreted as physical aircraft states or used to improve a detector.

## Prespecified comparison

For each bag I will enumerate message envelopes and retain exact integer receive timestamps, topic/type/digest identity, payload lengths and SHA-256 payload fingerprints for the comparison. For each processed message on a raw-present topic/type/digest, I will test multiset containment in the raw messages using the full fingerprint including timestamp. I will separately report messages whose connection identity is absent in the raw recording, rather than treat added annotation topics as matching telemetry.

Primary endpoint: matched count / comparable processed-message count, separately for each cut; zero comparable messages is inconclusive. Secondary diagnostics: missing counts by connection identity, raw/processed first/last receive timestamps, and intersection of comparable message multisets between the two cuts. Matching timestamps alone are insufficient. Nonmatching results are retained without adaptive timestamp shifts or topic renaming beyond the library's documented ROS type-name normalisation.

I will save all comparable envelope/fingerprint rows as compressed derived CSVs plus aggregates and a small witness list; raw payloads will not be published. Hashes provide strong correspondence evidence, not mathematical proof of uniqueness or firmware authenticity. Matching messages supports provenance for this case only, not physical-flight independence, operational performance, or leakage in an unspecified published split.

## Verification and decision

I will verify CRC/SHA separately, recheck saved fingerprint aggregates independently, and use exact arithmetic for time differences. I will report failures, extra annotations, exclusions and ambiguous matches. If content correspondence is strong, the next gate is a transparent evaluation question with known partitions; if published assignments remain unavailable, no paper-specific accusation will be made. No claimed novelty follows from using ordinary provenance checks.
