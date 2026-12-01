# Part 35 — Aircraft-related question selection and public-data feasibility

Date: 1 December 2026. This is source and archive-metadata research, not a new trained model, aircraft simulator or demonstrated novel contribution. Scope remains civil, non-weapon aviation.

## Decision

I select the public fixed-wing IDF_DS release for the next **data-feasibility and sample-independence audit**, not yet as a final paper contribution. It offers inspectable archive metadata tied to actual small-UAV recordings rather than requiring invented aircraft parameters. My next question is: **what is an independent observation in this release—an original recording, a processed lap, or a derived file—and which evaluation claims can that hierarchy support?**

This is closer to aircraft evidence than another adaptive FD001 maintenance sweep. It does not turn an electric small-UAV dataset into a fighter model, establish transfer to jets, or demonstrate autonomous control. It is a necessary empirical foundation; a standalone novel paper still needs a specific surviving result and prior-art comparison.

## Candidates checked

| Candidate | Evidence checked | Decision and reason |
|---|---|---|
| X-56A aeroelastic reproduction | Previously archived P28/P29 and source timeline | Retain literature context. The historical source states restricted data/omitted physical values; current public reproducible-model availability remains unverified. Do not invent a validated model. |
| NASA electric-UAV battery prognosis | NASA source page S19 | Landing page describes ground tests with emulated profiles, and links a PDF. That page does not establish acquisition of numeric battery traces. Defer a dataset-based experiment pending actual data access. |
| PARASITE atmospheric UAS/reference measurements | Current Zenodo metadata S20 | Record currently says restricted, superseded, with no publicly exposed file entries in the API response. Defer; do not treat a public description or a licence label as file access. |
| Small fixed-wing telemetry measurement/evaluation study | Public S21 metadata plus bounded ZIP-directory inspection | Select for the next audit. Public archives exist and their member lists can be inspected, but independence, channel semantics, reference measurements and completeness are not yet established. |

These are evidence-based feasibility decisions, not numeric novelty scores or a claim that every alternative has been exhausted. The NASA catalogue's resource-type label does not itself establish a usable numerical dataset. S20's access status is a dated observation, not a permanent judgement about successor records.

## The fixed-wing release: what is reported and what was observed

The creator's S21 record describes 240 autonomous missions across two onboard configurations and two circuits. It states grouped/ungrouped layouts, telemetry channels and a calibration caveat. The metadata identifies a CC-BY-4.0 licence and two archives, about 0.581 GB and 2.122 GB. These are source descriptions, not my independent validation of mission count, sensor accuracy or hardware capability. [Primary record](https://zenodo.org/records/16992976).

I acquired the original API metadata and used bounded HTTP Range requests to read only ZIP directory structures. The server returned the requested ranges. I did not download the complete 2.7 GB corpus, evaluate a predictor, or open numeric telemetry values. The directory inventories retain each member path, declared compressed/uncompressed sizes and declared CRC. Those CRC values were read from metadata; they are not full member-integrity checks.

| Directory observation | Speedybee archive | Pixhawk archive |
|---|---:|---:|
| File entries, excluding directories | 252 | 17,226 |
| CSV entries | 222 | 17,210 |
| Raw `.ulg` entries | 0 | 13 |
| Paths under `Grouped flights` | 0 | 120 |
| Total declared uncompressed bytes | 2,931,795,820 | 5,938,557,128 |

The Pixhawk tree contains `lap_...` folders as well as grouped CSVs and 13 raw logs. The Speedybee processed CSV paths also use lap identifiers. File count, lap count, raw-log count and number of independent physical flights are different quantities. The mismatch in categories does **not** prove incorrect authorship, duplicated data, leakage or missing flights. A raw log may contain several segments, and other explanations remain possible. The source-to-derived mapping must be verified before any such conclusion.

The largest grouped Pixhawk CSV is declared as 14,427,627 bytes; the largest member in that archive is 165,692,958 bytes. This suggests a selective, one-file-at-a-time inspection is more appropriate than loading the entire expanded corpus. It is not a measured RAM benchmark, guaranteed laptop feasibility, or permission to assume the stored types/row counts. No extra runtime or model was installed.

## Closest prior work and limits of this search

P36 is the 2026 data paper associated with this release. I checked publisher-linked bibliographic metadata and the author-institution/indexed abstract. Full-text retrieval attempts encountered publisher access handling or timed out; I do **not** claim to have read its methods. Its stated mission count is therefore a source claim that still needs reconciliation with the release's grouping hierarchy. [Article DOI](https://doi.org/10.1038/s41597-026-06716-3).

P37, Xiao and Lin's 2026 IEEE Access article, already discusses public-UAV telemetry feature provenance, conservative evaluation and decision-risk benchmarking. I screened the publisher's indexed abstract and verified bibliographic metadata via Crossref. The full methods/code were not acquired or reproduced. This is enough to flag close prior art, not to conclude its protocol is identical to ours. A provenance or grouped-splitting study cannot be advertised as a new general method merely because it uses another archive. [Primary article](https://doi.org/10.1109/ACCESS.2026.3728890).

The search was targeted, not systematic. No field-wide first, new algorithm or publication readiness is established. I have not inferred a new limitation from the absence of a search result.

## Included documentation actually read

I retrieved and read both small README members. They are byte-identical, with member CRCs checked by `zipfile`. The README treats a lap/flight as a shared label and says grouped and ungrouped layouts contain the same data. It also records a calibration caveat for entries 117–120. It does not establish a raw-recording-to-segment mapping. Neither copying layouts nor using the word flight proves the segments are independent sorties. I have not applied a calibration correction or inferred missing grouping from the text.

The first documentation request failed with HTTP 500; subsequent bounded attempts also encountered an invalid ZIP response before succeeding. Those are acquisition failures, not evidence of a corrupt public archive. Original bytes, successful range hashes and retry outcomes are retained. Full-archive checksums are still unverified.

## Proposed next audit and stopping rules

Before training or selecting an evaluation target, I need to inspect the release documentation and establish a mapping from derived sample identifiers to source recording, circuit and configuration. I should distinguish measured sensor channels from estimator outputs and author-derived variables, verify time bases/units and identify an independently defensible reference where a measurement-accuracy claim is intended. A logged estimate cannot simply be relabelled ground truth.

If that provenance can be recovered, a subsequent frozen study could test whether conclusions change when correlated segments remain grouped by their original recording. Its exact target, features, baselines and metrics must be defined only after the observed channel semantics and closest methods are understood, with no held-out numerical outcomes used to choose a favorable result. A source-group mapping based on guessed filenames is not adequate. If grouping or a meaningful target cannot be justified, I will document the failure and revise the question instead of generating synthetic evidence to fill the gap.

Neither a new dataset nor a new grouped split automatically creates a contribution. A publishable empirical result would need to show a specific, reproducible consequence not already established for this setting and to acknowledge the limits of its sample size and reference measurements. No improvement or discovery is promised before that test.

The final aircraft-related paper remains conditional on this evidence. Earlier maintenance and instruction-interface pilots stay archived as separate work; they are not being silently merged into an aircraft design. No flight-control, navigation enhancement, trajectory optimization or weapon-use implementation occurs in this batch.

## Reproducibility

Acquisition and failure records: `07_logs/part_35_source_acquisition.json`. Metadata: `01_sources/artifact_metadata/S20_wind_record.json`, `S21_fixedwing_record.json`, `P36_crossref.json`, `P37_crossref.json`. Directory requests/counts: `07_logs/part_35_remote_directory_audit.json`; member inventories and derived counts: `04_data/aircraft_candidate_audit_v0_1`. Small archive documentation retrieval has its own log; only acquired, actually reviewed text may be cited as read.

Whole-archive MD5 values are publisher-declared and **not verified** by this partial access. Source member lists have reproducible request hashes, but no archive-wide integrity claim follows. All failures are retained and no restricted access was attempted.
