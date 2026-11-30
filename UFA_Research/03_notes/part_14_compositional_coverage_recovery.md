# Recovering grammar coverage with compositional clauses

Date: 30 November 2026.

I examined v2.1 coverage failures and specified v2.2 before implementation/replay. The extension recognises labelled fields before or after a single directive, a declared record heading, field prefixes, and explicit missing-information annotations. Assertions are checked against every parsed field. An equivalence explanation is supported only when exact canonical quantities really agree. No unknown text is deleted and no case IDs enter the recognizer.

Nineteen regression checks passed: the prior eleven checks plus eight additional checks for the new constructions and their negative cases. These are developer-authored checks, not independent language validation. I replayed the same 101 authored/saved candidates without running either model again.

| Measurement | v2.1 | v2.2 |
|---|---:|---:|
| Original instructions recognised | 11/36 | 21/36 |
| Labelled probe instructions recognised | 13/14 | 14/14 |
| Correct probe candidates withheld | 1 | 0 |
| Correct 0.6B responses withheld | 4 | 2 |
| Correct 4B responses withheld | 24 | 14 |

Both versions have zero wrong releases in these labelled development pools, with their actual release denominators retained in the machine-readable summaries. The new grammar abstains on all six unlabelled boundary inputs; those are not counted as reference-correct decisions. No previously covered candidate row is lost and no common-covered interpretation changes in this replay.

The new recognizer agrees with provisional references on 21/21 covered original instructions and 14/14 covered labelled probe instructions. These are known development fixtures, and the extension was designed after inspecting their failures. This is evidence of a targeted repair, not unseen robustness or an independently validated success rate.

## What the rules fix

Reordered labelled fields no longer fail merely because the record directive appears later. Missing-unit/reference/site annotations no longer become unknown trailing text. They also cannot silently override supplied values: contradictory assertions remain unresolved, including an assertion before a later supplied field. The same-value explanation is checked with exact rational unit arithmetic; a false equivalence does not get discarded as commentary.

Tests include new combinations of site/value/order and negative assertions, rather than only replaying the exact development sentences. This supports the implemented constructions but does not make those tests independently authored. The recognizer imports the frozen v2.1 primitives and retains its source-span and full-consumption behaviour.

## Remaining weakness

There are still 15 unsupported original instructions, including 14 provisionally correct 4B responses. Remaining forms include `For ... use ... as ...` bindings, more complex relational single-site constraints, context/background preambles, active PDF-export language and unsupported command/preposition arrangements. The exact remaining IDs, inputs and reasons are in `remaining_coverage_gaps.csv`.

D006-V3, the remaining wrong 4B response, is still outside this grammar; withholding it is not evidence that the new checker understands its contradiction. The original parser has complete original-fixture coverage but fails targeted probes, so neither baseline is a general oracle. Recognizer-only interpretation remains sufficient on the covered subset; an LLM benefit has not been established there.

The next coverage extension must specify additional compositional constructions before replay, preserve negative cases and report any wrong agreement or correct-withholding regression. Full methods/artifact review and a defensible evaluation procedure are still required before claiming a new contribution. This batch creates no aircraft result, new model score or statistical generalisation claim.

## Evidence

Specification: `00_admin/metadata_recognizer_v2_2_spec.md`. Replay: `06_experiments/results/metadata_v2_2_development_v0_1`, including full traces, parent-source snapshots and four-baseline summaries. `report_metadata_v2_2.py` checks source hashes, compares versions, saves the compact/remaining-gap CSVs and regenerates the graph/report. Earlier versions and reports remain unchanged.
