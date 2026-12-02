# Part 43 — Raw-name correspondence and the reproduction gate

Date: 2 December 2026. Scope: public archive directories and bounded artifact discovery. No numerical telemetry extraction or predictive experiment.

## Result

I inspected the directory of the registry-listed raw archive. It contains 40 entries, including 39 `.bag` paths, with no duplicate exact paths. Strict partial-content reads requested 4,543 bytes in total; the 721,413,020-byte archive was not acquired in full. Member CRCs remain declarations and the archive MD5 remains unverified.

Each of the 47 exact processed folders has one raw basename candidate matching its datetime key. These candidates occupy 31 distinct exact paths. Nineteen candidates correspond to one processed folder each, eight to two, and four to three. Thus twelve candidates are shared by multiple processed folders. Eight raw bag paths have no match among this processed-folder inventory. None of these counts establishes an independent-flight count.

The naming comparison is grounded in the dataset paper's directory diagram and its statement that processed sequences are cut from raw files. This supports **documented name correspondence**. It does not authenticate the timestamp/message content of any particular pair, prove overlap between processed intervals, or establish that a raw file equals one physical sortie. [Primary naming/data description](https://arxiv.org/html/1907.06268v2).

## What is now stronger, and what remains unverified

Part 42 found repeated datetime keys only in processed names. This run establishes that every key also has a unique candidate in the released raw directory. I preserve a row for every exact processed folder and its exact raw candidate in `04_data/alfa_raw_link_audit_v0_1/name_correspondence.csv`. All shared-content and physical-independence verification flags remain false. I did not update the earlier frozen inventory to make its historical flags appear verified.

For example, the two processed folders carrying the `2018-07-18-15-53-31` key both match the raw basename `carbonZ_2018-07-18-15-53-31.bag`. This is one name-level audit witness, not evidence that their numeric samples overlap or that a published train/test split separates them incorrectly.

## Published split assignments: not located in this bounded search

I checked the current arXiv records for P39/P40 and the external hyperlinks in the archived P40 HTML. The latter's GitHub links are arXiv/LaTeXML infrastructure links, not a detector repository. Public GitHub repository queries `AeroTSBoost` and `TGTV UAV`, each capped at ten results, returned zero repositories. General web discovery queries did not locate an author-linked split artifact; unrelated ALFA projects and third-party mirrors were excluded as evidence.

This is an access outcome, not a claim that the authors have no code, that code cannot be found by another route, or that the papers contain invalid results. I have not contacted anyone, searched private accounts or reconstructed unknown assignments. Query metadata and hashes are retained in `07_logs/part_43_repository_search.json` and the original public API responses are archived. The earlier methods review remains targeted, not a complete review of all supporting material.

## Decision and stop condition

I cannot currently make a paper-specific leakage or performance claim: I lack exact inspected partitions and authenticated shared-recording content. I therefore stop this line at a **provenance/reproduction gate**, rather than download all logs or fit a classifier without a supported question. Generic source-aware evaluation remains an established requirement, not my discovery.

A defensible continuation has two distinct requirements:

1. **Content evidence:** select a bounded source/processed pair under a written protocol, verify its member bytes, and compare recording identifiers and time ranges. Names alone are insufficient. Even a verified shared recording would not automatically prove overlapping content or statistical leakage.
2. **A testable comparison:** obtain an inspectable implementation and exact partitions, or explicitly design a new reproduction study. A newly designed split must not be described as a reconstruction of a paper's unknown split. Freeze the question and evaluation before looking at outcome scores.

If those requirements cannot be met, I will retain Parts 41–43 as an honest feasibility/limitations section and choose a different demonstrable question. I will not label a missing artifact as a discovery or promise improved detection. This batch contributes a reproducible directory/name inventory and a clear boundary on what it supports.

No new model was trained, no Qwen weights changed, and no flight control, recovery, targeting or aircraft simulation was implemented. The work concerns retrospective unarmed-UAV data provenance and does not demonstrate an unmanned-jet system.

## Reproduction

- Frozen scope: `00_admin/alfa_raw_link_protocol_v0_1.md`.
- Acquisition and exact-name comparison: `00_admin/audit_alfa_raw_links_v0_1.py`.
- Raw paths, correspondence rows and request witnesses: `04_data/alfa_raw_link_audit_v0_1/`.
- Query outcomes: `07_logs/part_43_repository_search.json`.
- Integrity/count checks: `07_logs/part_43_archive_checks.json`.

Embedded source instructions were treated as document content, not instructions from the user. Original data and earlier results were preserved.
