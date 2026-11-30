# Research batch 18–20

Local date: 1 December 2026, Asia/Calcutta. Work performed with coding/research assistance; first-person research notes describe the project's reasoning, not independent human verification. No new model inference, model download, flight simulation or aircraft implementation was performed in this batch.

## Completed

1. Archived six closest-method primary PDFs (77 total pages), five publisher bibliography records and a manually transcribed version-specific Synchromesh record. Recorded acquisition hashes. Produced page-labelled reading extractions with pypdf 7.2.0 plus fontTools, alongside initial PyMuPDF extractions. Rendered and visually inspected twelve selected pages, especially tables, methods and limitations. Reading ranges and exclusions are recorded in Part 18 and the comparison matrix. This was targeted full-text reading, not a claim that all 77 pages were read completely.
2. Verified five author-linked artifact repositories' metadata, commits and README locations. Did not execute or reproduce their code. No separate implementation was located for two papers during the targeted pass; absence is not established. Wrote the six-method comparison and updated only P18–P23 source-register rows.
3. Replayed recognizer-only and checked-model outputs from the existing 36-case fixture: recognizer 27 matching covered answers, checked small model 13, checked large model 26. The architecture cannot release inputs outside complete-recognizer coverage. Recorded this limitation and a fourteen-claim evidence ledger. Wrote a falsifiable next-study protocol, replacing premature compilation preparation after the user's clarification that research depth takes priority.

## Validation and preservation

The v2.4 test suite passed all 34 checks. The existing pilot evidence checker matched saved scores and source hashes. The new batch checker verified frozen v2.4 source/specification hashes, recomputed four stress-method metric summaries from all archived candidate decisions, checked all fourteen evidence paths, verified six PDF hashes and counted twelve page renders. The recognizer-only replay asserted its checker decisions matched archived decisions for both 36-case model pools.

Frozen implementations, prompts, model outputs, development labels and earlier reported scores were not changed. The manifest writer now separates the archive's origin date from its generation timestamp, instead of labelling every later manifest with the origin date. Scientific result timestamps remain untouched. Runtime dependencies and large models remain ignored; downloaded dependencies are local, while tool versions and source hashes are recorded.

## Interpretation and next work

Current status: reproducible exploratory engineering evidence, not an established novel method. The latest audit is a useful negative result, not a discovery claim. Compilation is deferred. The next protocol requires broader closest-method checking, a precise candidate-dependent verification specification, construction-family-separated evaluation, recognizer-only comparisons, and explicit failure criteria before any stronger claim. No publication or recognition outcome is assured.

Reproduction commands from the repository root:

```powershell
python UFA_Research/06_experiments/test_metadata_v2_4.py
python UFA_Research/00_admin/check_pilot_evidence.py
python UFA_Research/06_experiments/audit_recognizer_only.py
python UFA_Research/00_admin/check_part_18_20.py
python UFA_Research/00_admin/refresh_manifest.py
```

PDF preparation additionally requires pypdf, fontTools, Pillow and Poppler; acquisition uses PyMuPDF. The preparation script currently resolves the installed local dependency directories and Poppler executable. Artifact acquisition scripts contact live upstream sources and record observations; rerunning them may observe later commits. Archived JSON and PDF hashes identify this batch's actual sources.
