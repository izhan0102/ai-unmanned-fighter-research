# Part 57: annotation schema and independent counting units

2 December 2026. I parsed the actual `mapping.json` at dataset revision `774a336a1d1d06b248927a35c2ea1f6869e9e1a4`, using a parser that rejects repeated JSON object keys. The [protocol](../00_admin/uav_sead_metadata_audit_protocol_v0_1.md) predates mapping acquisition. The schema adapter was necessarily defined after inspection and is recorded as such in the result, rather than presented as a fully prespecified schema.

Each mapping key has an `annotations` list. Each annotation object contains `class`, `note`, `timestamp` and `ranges`. Ranges consist of topic names and lists of endpoint pairs. The timestamp is created when an annotation is saved in the reviewed tool source; it is not a verified recording time or independent-flight identifier. I preserve source keys and fields unchanged in the original JSON.

I measured 1,396 unique keys, 1,407 annotation objects and 1,404 distinct file/class memberships. Eight files have two distinct classes. Three files contain repeated annotations of the same class, so counting annotation objects would inflate three published class totals. An annotation object is not a unique flight or unique physical event.

| Stored source class | Unique file memberships | Annotation objects | Interval records |
|---|---:|---:|---:|
| Normal | 900 | 901 | 0 |
| Mechanical | 47 | 47 | 75 |
| External Position | 197 | 198 | 248 |
| Global Position | 41 | 42 | 99 |
| Altitude | 78 | 78 | 146 |
| Uncategorized | 141 | 141 | 0 |

`Mechanical` is the tool's stored name; I associate it with the paper's Mechanical and Electrical category only for count comparison. All six distinct-file totals match the paper/card. The disjoint file partition is 900 Normal-only, 141 Uncategorized-only and 355 with one or more anomaly classes. I found no Normal/other-class co-occurrence within a single mapping key.

All 568 recorded endpoint pairs are nonnegative integers in increasing order. This is a structural check only: I did not verify their bounds against log contents, clock units, physical onset/offset or true event count. Overlap among topics and windows means summing intervals would not establish unique anomalous duration. Normal and Uncategorized annotations have empty ranges in this release; that alone is not a malformed record. One External Position-labelled file, `2018-07-25/sess006/log001`, also has no marked interval. It can be a file-level label but cannot supply an interval from this mapping.

Original annotations, per-file records, annotation-object rows, interval rows and all source hashes are retained. Main outputs are in [audit v0.2](../06_experiments/results/uav_sead_metadata_audit_v0_2/result.json). Initial v0.1 outputs are preserved; v0.2 separates zero-size objects from nonempty duplicate identities and does not change source labels.
