# Five-task research batch: Parts 21–23

Date: 1 December 2026, Asia/Calcutta. Work used automated coding/research assistance. No model training, fine-tuning, new model inference or aircraft simulation occurred. Pretrained Qwen weights and frozen earlier evidence remain unchanged.

## Task accounting

1. Expanded closest-method reading: four primary PDFs archived. P24 scanned pages 1–4 visually read; P25 methods pages 2–4, P26 v1 pages 1–4 and P27 pages 7–8/11–12 reviewed. Ten selected pages rendered and visually inspected. P26's archived PDF title differs from the current index title; P27's report date is January 2023 despite its 2022 identifier. Exact scopes and exclusions are in Part 21. Two additional author-linked code repositories had metadata/commit/license records verified; no external implementation was executed. Broad novelty is rejected, not asserted from an incomplete search.
2. Defined an explicit contribution test: whether mechanically verified spans and rational unit arithmetic justify correct candidate acceptance beyond recognizer coverage. The null is easy to falsify with genuine literals in the wrong semantic roles. No model benefit was assumed.
3. Implemented a separate limited checker, deterministic post-hoc span adapter and nine mechanism tests. It emits `evidence_consistent`, not a meaning certificate. Non-record semantics and unrestricted language are explicitly unimplemented.
4. Generated four development inputs and 32 challenge inputs in eight distinct construction families (100 authored candidates overall). The generator imports no subject checker/scorer. Froze 17 source/input artifacts before first challenge execution and copied them into the run. References remain common-author policies; this is not independent human validation or a blinded holdout.
5. Ran the frozen five-rule comparison, recognizer-only baseline, and separate saved-output replay for both models. Archived every wrong evidence-consistent candidate. Recorded offline repeated-block timings and whole-process RSS, with limitations. Generated PNG/SVG figures and plotting data from measured results, then visually inspected the figure. The span mechanism fails the promotion gate: 28 wrong authored challenge candidates and incorrect saved-model outputs pass. Per protocol, no long fresh inference or constrained-generation experiment follows a failed small-probe gate; those conditions remain unimplemented and unclaimed.

## Aircraft scope and outcome

Part 23 ties the failure to instruction interpretation and lists evidence gaps across physical quantities, airframe/energy, state, control, computing and integration. It prevents this software experiment from being portrayed as an unmanned-jet development solution. No invented aircraft characteristics, combat functionality or operational readiness claims were added.

Outcome: completed a bounded falsification cycle, rejected a weak proposed extension, retained reproducible negative evidence, and deferred manuscript compilation. No novel-method or publication guarantee is made. The next research decision should concern a sourced, bounded unarmed aircraft problem rather than another unsupported software novelty claim.

A separate sensitivity check removes the broader paraphrase family without changing labels or primary results: 16 correct and 28 wrong candidates remain evidence-consistent among 84 candidates. This preserves the negative conclusion despite that possible wording ambiguity. A new eight-entry claim ledger records this batch's supported findings and unperformed conditions.

## Reproduction and preservation

Use the committed fixture/freeze and snapshots. The original runner refuses an existing output directory; do not erase evidence just to rerun it. The batch checker independently replays saved decisions against the frozen snapshot and verifies source/data hashes. The graph script can regenerate derived figures without inference.

```powershell
python UFA_Research/06_experiments/test_span_evidence_v0_1.py
python UFA_Research/06_experiments/test_metadata_v2_4.py
python UFA_Research/00_admin/check_part_21_23.py
python UFA_Research/06_experiments/report_span_evidence_v0_1.py
```

Source acquisition scripts are provenance utilities, not instructions to overwrite originals. Runtime/library dependencies remain local and ignored. Large pretrained model binaries are not pushed; existing revision/checksum/license records identify them. The research archive retains review outputs and source records, not a complete mirror of every web result.
