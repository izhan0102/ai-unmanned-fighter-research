# Second-recording replication protocol

Date: 2 December 2026. Frozen before second-case member acquisition or message outcomes.

I will replicate the Part 44 opaque-message containment analysis on one different released raw recording and all of its processed bag cuts. Selection uses only previously frozen directory metadata: among name-correspondence groups with at least two processed folders, excluding the first case, retain groups whose raw and processed members are each under 200,000,000 uncompressed bytes and whose summed compressed sizes are under 31,000,000 bytes. Choose the smallest summed compressed size, with exact raw path as tie-breaker. This is a cost-based convenience case, not random or representative sampling. Save the complete ranking and chosen member paths before acquisition.

Acquisition reuses the earlier strict partial-content/ZIP routine, with 32,000,000 requested range-body bytes and 1 MiB per request. Verify complete member sizes, CRCs and SHA-256. Retain source bytes only in ignored local storage; publish derived fingerprints, aggregates and provenance. Do not replace an unfavourable case.

Use the unchanged Part 44 scan function and fingerprint definition: topic, normalised type, type digest, exact receive timestamp, opaque payload SHA-256 and length. Report raw-present-identity multiset containment, all nonmatches, raw-absent identity counts, and sibling fingerprint intersection. Save results before diagnostics. Do not fit a detector or decode aircraft-state fields.

The first case suggested a local payload difference on `/mavros/state`. For the second case I will test that specific replication hypothesis separately: pair that topic by exact envelope; record missing/ambiguous counterparts, lengths, first-12-byte equality and every differing offset pattern. Do not drop any topic or adjust primary results. A different pattern is a retained negative replication, not grounds to change the hypothesis.

Afterward, build a manifest that distinguishes exact file identity, name-level raw correspondence and content-supported source grouping. Do not label two released raw files as independently verified physical flights. With only two verified source groups there is no three-way source-held-out train/validation/test allocation; no predictive generalisation claim will be made.

The contribution gate also requires targeted current prior-art review. Existing source-aware evaluation or provenance tools must be credited. A repeated standard check is not automatically a novel contribution, and shared recording identity alone is not proof of leakage in a paper with unknown partitions.
