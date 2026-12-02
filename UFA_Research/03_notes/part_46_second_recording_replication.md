# Part 46 — Replication on a second released recording

Date: 2 December 2026. Completed prespecified provenance replication; no model training.

I tested a second source recording instead of extending the first case indefinitely. The selection rule was frozen before message acquisition: choose the lowest summed compressed-member size among the eight eligible multi-cut groups, excluding the first case. The chosen raw member is `raw/carbonZ_2018-09-11-14-22-07.bag`, with its two processed bag cuts. This is a cost-selected convenience case, not random sampling or evidence across aircraft platforms.

## Acquisition and method

Three complete members were acquired with 19,354,480 requested range-body bytes, below the 32,000,000-byte cap. Their uncompressed sizes are 111,410,590, 8,836,427 and 4,881,723 bytes. Whole-member size, CRC and SHA checks passed and were separately rechecked. Whole data-archive MD5 values remain unverified; original members stay local and ignored, with hashes and acquisition witnesses archived.

The original Part 44 scan helper was reused unchanged. Matching combines topic/type/digest, exact integer receive timestamp, opaque payload SHA-256 and length, with multiset counts. The new driver saved its configuration before reading messages. No physical-state fields were decoded and no detector was fitted.

## Replicated primary result

| Second-case cut | Comparable messages | Exact raw matches | Nonmatches |
| --- | ---: | ---: | ---: |
| Cut 1 | 67,580 | 67,465 | 115 |
| Cut 2 | 36,931 | 36,868 | 63 |

All processed connection identities were present in the raw member. The raw contains 402,275 messages. The sibling exact-fingerprint intersection is zero. The primary results were saved before the byte-pattern diagnostic, and nonmatches remained in the denominator.

The specific pattern found in the first case was tested prospectively here: all 178 nonmatching messages are on `/mavros/state`; each has a unique exact-envelope raw counterpart, the same payload length and equal first 12 bytes. Only zero-based bytes 17 and 18 differ. That repeats the observed pattern without interpreting its field meaning or cause.

Across both cases, 236,155 of 236,555 processed messages match their respective raw member exactly. All 400 remaining messages have the localised byte-difference evidence. This pooled count describes these four cuts only; the messages are not independent statistical replications. There are two source cases, not 236,555 independent experiments.

## Verification and implication

The checker independently reaggregated all 506,786 second-case fingerprint rows, rechecked source bytes, time endpoints and multiset results, and reread all 178 diagnostic payload pairs. It relies on the same pinned reader; it is not a second independent ROS implementation.

This strengthens the first case's reproducibility evidence. It does not establish a universal export rule, a dataset bug, physical-flight independence, a new algorithm or detector performance. The next contribution decision must account for existing grouped-evaluation work rather than present this standard provenance method as a discovery.

Protocol and ranking: `00_admin/alfa_replication_protocol_v0_1.md` and `04_data/alfa_replication_case_v0_1/selection_before_acquisition.json`. Acquisition: `04_data/alfa_replication_case_v0_1/acquisition.json`. Results and all derived fingerprints: `06_experiments/results/alfa_replication_fingerprints_v0_1/`. Verification: `07_logs/part_46_replication_checks.json`. Two-case figure and numeric values: `05_figures/alfa_replication_v0_1/`.
