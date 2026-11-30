# Frozen-candidate finite construction stress test

Protocol date: 30 November 2026. Final report verification: 1 December 2026 (Asia/Calcutta).

I saved the stress protocol before generation and verified the v2.4 source freeze before and after execution. I made no checker changes on this pass. No model inference occurred. The generator imports no subject parser/checker/scorer; it renders a declared finite construction set and uses Decimal labels. A separate Fraction calculation agrees with every stored numeric conversion. This checks arithmetic, not independent linguistic interpretation.

The 36 parameter contexts cross three sites, two references, three duration representations and two height representations. Sixteen families produce 576 raw instructions. Deduplication removes 66 exact duplicates, leaving 510 unique instructions: 390 construction-labelled cases and 120 boundary cases with no forced task label. No exact prior development string is included. Construction/template overlap and common authorship remain; absence of exact strings does not make this an independent holdout.

Deduplication particularly affects omitted-field and wrong-dimension forms whose text does not use every parameter. All context memberships and raw/unique family counts are preserved. The first parameter representative supplies mutation examples for a deduplicated input; mutations are finite examples, not an enumeration of every possible wrong answer.

## Observed results

The unchanged recognizer covers and agrees with all 390 construction-defined references, abstains on all 120 declared boundaries, and records 0 case runtime errors. This is finite construction consistency, not a proof for all grammar strings or arbitrary English.

| Checker | Labelled candidates released | Incorrect released | Correct withheld / 390 |
|---|---:|---:|---:|
| Schema only | 1680 | 1290 | 0 |
| Original checker | 330 | 72 | 132 |
| Frozen v2.4 | 390 | 0 | 0 |
| Abstain all | 0 | 0 | 390 |

The 1,680 labelled candidate responses contain 390 construction-correct answers and 1,290 authored wrong mutations. The remaining 120 candidates belong to unlabelled boundaries. The frozen checker releases all 390 correct candidates and flags all 1,290 supplied wrong candidates. Its wrong-release count is zero on this set only. Abstain-all also has no wrong release but withholds every correct answer; its selective error is undefined because nothing is released.

The original checker releases 330 labelled candidates: 258 correct and 72 wrong. Of its 72 wrong releases, 48 use the dropped-hundreds mutation and 24 ignore explicit non-creation. It also withholds 132 correct candidates: 96 flags and 36 unresolved cases. These counts describe these selected mutations, not errors produced by an LLM or their prevalence in natural language.

Boundary outcomes remain separate: the frozen checker is unresolved for all 120. The original checker agrees on 48, flags 60 and is unresolved on 12. No semantic accuracy score is assigned to boundary candidates because a complete task-answer policy is intentionally not supplied.

## Why the clean result is limited

The generator was designed with knowledge of the declared grammar and earlier failures. Broad success on supported constructions is expected from a compatible implementation; increasing case count does not create independent evidence. The mutation operators also reflect known failure types. The test can reveal implementation inconsistencies and failure-mode regressions but cannot estimate deployment error probability, represent operator language or prove novelty.

There are only 36 reused parameter contexts and sixteen construction families; candidates and strings are highly related. I report finite counts and no significance test or population confidence interval. No false-release guarantee follows from zero observed failures. Source spans and agreeing arithmetic implementations are not formal semantic proofs.

The original nine unsupported development instructions are not made supported by this result. The raw local-model scores remain 13/36 and 35/36. Recognizer-only output already supplies meanings on the supported grammar, so an added LLM benefit remains unestablished.

## Next evidence gate

The next useful work is a detailed closest-method/artifact comparison and a clear claim-to-evidence map before more headline benchmarks. Any bug fixes prompted by this stress set need a new version and subsequent evaluation; this set then becomes development material. Formal-language construction labels can support a synthetic study without pretending independent human annotation exists. General natural-language claims require a different evidence design.

Evidence: `00_admin/frozen_stress_protocol_v0_1.md`, generator, `04_data/frozen_stress_v0_1`, frozen-source configuration/snapshots, one complete trace per case, 1,800 compact candidate decisions, empty case-failure list, per-family CSV, figure data and hashes. `report_frozen_stress.py` recomputes saved candidate metrics and regenerates this report/graph without inference or subject changes.
