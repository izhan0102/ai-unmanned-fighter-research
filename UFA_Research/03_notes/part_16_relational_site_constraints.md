# Relational single-site requirements

Date: 30 November 2026.

I specified and implemented simultaneous requirements on the fictional single-site record field. The parser retains explicit required-site roles and constraint spans; distinct required values produce site_conflict clarification. Equal repeats do not automatically conflict. An explicit assertion that equal values are incompatible is unresolved. Alternatives and revision language are not silently converted into simultaneous constraints.

The latest regression suite has 34 checks: the prior 26 plus eight tests of the new constructions and their negative cases. All pass. The additional cases use changed sites, quantities and field order as well as equal values, alternatives, revisions, negated requirements and unbound annotations. These remain developer-authored checks.

| Development replay measurement | v2.3 | v2.4 |
|---|---:|---:|
| Original instructions recognised | 24 | 27 |
| Correct 4B responses released | 24 | 26 |
| Correct 4B responses withheld | 11 | 9 |

Newly recognised instructions: D006-V1, D006-V2, D006-V3. No previously covered row is lost and no common-covered interpretation changes in this replay. All 13 correct smaller-model responses remain released; all 14 labelled probe instructions remain covered; the six unlabelled boundary cases remain unresolved. There are no observed wrong releases in these labelled pools, with actual denominators retained in the summaries.

## The known 4B failure is now interpreted, not merely excluded

D006-V3 requires ALPHA and BRAVO as incompatible values for one site field and states that neither supersedes the other. The saved model output chooses ALPHA. Earlier grammar versions left the input unresolved. v2.4 produces the provisional expected site_conflict clarification and flags the saved output as covered_disagreement. The full instruction, raw model response, source trace and checker decision are retained in the version-comparison file.

This is a repair designed with knowledge of the failure, not a new held-out discovery. The model output is not repaired or replaced, and its raw 35/36 score is unchanged. The original fitted parser also flags this known conflict; v2.4 is not the first system to detect it.

## Remaining limits and next evidence gate

Nine original instructions remain outside the grammar; all nine saved 4B responses match their provisional references but are withheld. Their inputs/reasons are listed in remaining_coverage_gaps.csv. Remaining groups include context preambles, active export requests, named-site headings, simultaneous-duration language and a duration introduced by for. Broad language understanding is not established.

The same 101 authored/saved candidates have been reused throughout development. More patches that improve those scores would still not demonstrate unseen robustness. Before interpreting the method as a contribution, I need to freeze a scope, compare the closest published methods/artifacts in detail, and define a separate construction-based stress evaluation with explicit limits. Construction-defined synthetic labels can test a declared formal language; they do not constitute independent natural-language annotation.

Recognizer-only output remains sufficient within its covered subset, so the evidence still does not establish an added LLM benefit there. No new inference, runtime benchmark, statistical generalisation, formal correctness proof or aircraft capability is claimed.

Evidence: v2.4 specification and modules; `metadata_v2_4_development_v0_1` replay with all parent snapshots; source-hash checks, known-failure trace, remaining-gap CSV and graph. The report script regenerates the report and figure from saved outputs, preserving earlier versions.
