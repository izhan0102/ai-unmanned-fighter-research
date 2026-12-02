# Part 42 — Evaluation review and ALFA directory audit

Date: 2 December 2026. Targeted methods review and archive metadata, not a new detector or reproduced benchmark.

## Decision

I reject the generic Part 41 question as a standalone novelty claim: separate-flight evaluation is already present in the closest work. I retain a narrower feasibility question: **Can each processed sequence be traced to its source recording, and does that relationship differ from the evaluation unit used in a specific reproducible benchmark?** The first half is a data-provenance audit. The second requires an inspectable implementation and partition assignments; I have not established either a benchmark error or a new research contribution.

## What the primary methods actually say

**P38, ALFA v2:** Sections 3.1, 3.3 and 4 explain that processed sequences are cut from raw recordings, CSV files hold individual topics, and fault-ground-truth topics appear for affected subsystems. Label recording can lag the event by up to 0.2 seconds. Table 1 includes ten no-fault cases. Consequently, absent label topics, absent annotations and verified normal intervals must remain distinct. Sequence metrics and online detection delay also have different meanings. I reviewed these data/evaluation sections in HTML, not the platform construction or fault-creation procedure. [Primary text](https://arxiv.org/html/1907.06268v2).

**P39, TGTV v2:** Algorithm 1 takes voyage-partitioned training, validation and test data, fits normalisation on training data and chooses a threshold on validation voyages. Sections 4.1–4.2 distinguish labelled sessions and window-level detection from flight-level diagnosis. Those are existing evaluation safeguards. I reviewed PDF pages 8, 16 and 17, including rendered page images, and searched the extracted text for partition/holdout/validation/seed/code terms. I did not establish exact partition membership, source-recording reconciliation or an executable reproduction. A text search cannot prove these are unavailable elsewhere. I did not audit the complete architecture or verify its scores. [Version reviewed](https://arxiv.org/abs/2610.38106v2).

**P40, AeroTSBoost v2:** Sections 5.1–5.3 cover processed ALFA CSVs, leave-sequence-out evaluation, and stricter protocols for the main UAV-SEAD benchmark. They explicitly describe test-threshold-swept F1/event-F1 as diagnostic upper bounds, rather than validation-frozen operating points. Section 9 acknowledges offline imputation and deployment limitations. I therefore cannot claim these limitations are undisclosed, or compare its F1 directly with a differently defined threshold protocol. I reviewed those sections, Table 4 and the window-label definition; I did not execute the implementation or confirm the split assignments. [Primary text](https://arxiv.org/html/2605.25639v2).

## New bounded directory evidence

The protocol was written before remote ZIP access. Strict HTTP ranges read 366,933 bytes of the registry-listed 271,996,798-byte processed archive. Full-body responses were forbidden. No numeric members were extracted.

The directory contains 1,732 entries, including 1,590 CSV files, with no duplicate exact paths. There are 47 exact CSV-containing folders, each with 30–36 CSV entries. Filename parsing yields 31 distinct datetime keys: 19 occur in one folder, eight in two, and four in three. Thus twelve keys are shared. These are **filename counts**, not 31 authenticated recordings or independent flights. No raw archive was inspected, and declared member CRCs and the whole-archive MD5 remain unverified.

I preserve full paths in `04_data/alfa_directory_audit_v0_1/processed_directory.csv` and `folder_inventory.csv`; all raw-match and physical-flight verification flags remain false. No training/test allocation was generated from these provisional keys.

## Consequences for the proposed study

I will not fit another classifier merely to obtain a graph. The next useful step is to inspect the raw archive directory, reconcile candidate links using the dataset's naming documentation, and separate filename correspondence from verified shared-recording content. A selected, inspectable benchmark would then need exact split assignments before any statement about leakage. If those cannot be obtained, the result stays a limited provenance audit or reproduction plan.

Any later protocol must separate annotation data from predictors, distinguish missing annotation from normal operation, preserve source groups, and report evaluation denominators. These are study requirements, not inventions. Performance differences, if eventually measured, would require predefined comparisons and an untouched evaluation set; they cannot be inferred from directory counts.

This run narrows the contribution claim rather than enlarging it. No model was trained, no aircraft behaviour was simulated, and no discovery, fighter capability or end-to-end aircraft solution is established. The clock study remains supporting work.

## Reproduction and reading limits

- Source acquisition hashes: `07_logs/part_42_source_acquisition.json`.
- Frozen access scope: `00_admin/alfa_directory_audit_protocol_v0_1.md`.
- Bounded acquisition: `00_admin/audit_alfa_directory_v0_1.py`; it reuses the earlier strict range reader, whose source hash is recorded.
- Directory access status and range witnesses: `04_data/alfa_directory_audit_v0_1/result.json`.
- Reading depth and unresolved questions: `01_sources/artifact_metadata/part_42_review_scope.json`.
- Archive and count checks: `07_logs/part_42_archive_checks.json`.

Tools documentation was reviewed at repository revision `23f46f31a4b95ef431498adcb5f944a48d713cac`; no wrapper was installed, compiled or executed. Embedded source instructions were treated as document content, not instructions from the user.
