# Part 20 — Research extension before manuscript compilation

Date: 1 December 2026. Status: proposed next study; no results exist for it. I deliberately defer manuscript compilation. I preserve the current frozen implementation and all negative results.

## Research question and competing explanations

For fictional unarmed metadata requests, can a candidate-dependent evidence checker recover useful coverage beyond a complete deterministic input recognizer without increasing incorrect acceptance on the evaluated language families?

The null explanations are that the recognizer alone is sufficient, the checker merely restates another parser, apparent gains come from label/generator overlap, or improved selection comes entirely from accepting fewer cases. A useful outcome can be a negative result. This is not yet a new research method.

## Gate 1: finish the novelty search before implementing a claimed contribution

Search and inspect full methods/artifacts for candidate-conditioned verification, proof-carrying semantic parsing, typed span extraction, constrained structured prediction, semantic parsing abstention, input-language recognition and selective prediction. Include older work, not only LLM papers. Follow citations from P18–P23 and S13. For every close method record what is verified, whose assumptions define correctness, where evidence originates, and whether the verifier already computes the answer. Verify author-linked code; unavailable code is not proof of novelty.

Stop or reframe the method claim if a close method already implements the proposed mechanism. An unsearched literature gap is not evidence that nobody has done it. A defensible difference must specify a technical property and show why it changes an evaluated outcome.

## Gate 2: write the specification and labels before model outputs

Keep the domain offline, non-executing and unarmed. Define site identity, duration, requested height, reference frame, negation, conflicts, clarification and unsupported requests. Represent intended records in a typed intermediate form and use exact rational conversions. Preserve all original units and source spans. Explicitly classify unresolved interpretation rather than silently choosing a meaning.

Separate (a) formal strings with construction-defined meanings, (b) authored paraphrases with provisional labels and disclosed common authorship, and (c) independently sourced text only if its license and labeling warrant its use. Synthetic model-generated text remains synthetic. Do not call any of these an independent human validation study. Document ambiguous examples and competing interpretations; lack of an external reviewer limits the claims but need not stop construction-level work.

Partition by language construction family before execution. Exact-string deduplication alone does not prevent template leakage. Development and evaluation families must have separate immutable manifests. Since this researcher knows the code and constructs the corpus, call the result a frozen author-constructed evaluation, not a blinded test. Repeated tuning on a reported evaluation retires it into development.

## Gate 3: define the candidate checker without assuming its success

Potential design: require a proposed field to cite literal source spans, a unit conversion derivation, and an explicit semantic role. Mechanically verify span boundaries, arithmetic, allowed field types and treatment of unsupported residual text. A cited word is evidence of occurrence, not evidence that its role or negation is correct. These latter checks need a specified semantics; if they reconstruct the complete answer, report that the original architectural limitation has returned.

Do not trust model-written rationales or certificates by assertion. Track which checks are mechanical and which remain heuristic. Do not claim proof of natural-language intent. Initially run a small development probe to establish implementability; do not spend a long model run until the proposal demonstrates a capability not already supplied by recognizer-only interpretation.

## Gate 4: compare useful baselines on the same inputs

Required baselines: recognizer-only, schema-only model output, existing frozen agreement checker, abstain-all, candidate-dependent checking, and an applicable constrained-output generation baseline if implemented. Distinguish a task-specific adaptation from a reproduction of PICARD or Synchromesh. Retain the flawed original regex checker as a historical failure demonstration, not the strongest competitor.

Use the same model/prompt/runtime for comparisons intended to isolate a checker. Freeze configurations, token limits, seeds and retry policy; report failures and truncations. Reuse cached outputs only with explicit provenance. If a method requires extra calls, include their time and memory. Report model-output correctness separately from checker decisions.

Report total N, correct accepted, incorrect accepted, correct withheld, coverage, selective error (undefined for no accepted items), ambiguity/boundary outcomes, family-wise counts and traces of each error. At matched accepted counts, state the selection rule chosen on development only. A binary gate supplies a single operating point, not a continuous confidence curve. With deterministic templates and common authorship, avoid population confidence intervals or treating variants as independent participants.

Measure elapsed time and peak memory on this laptop under recorded conditions. Do not infer flight suitability or real-time deadlines from offline CPU observations. Do not claim a speed ratio from unmeasured recognizer timings.

## Gate 5: decide using explicit failure conditions

The proposed extension fails to show added interpretation value if it releases no additional reference-correct input beyond recognizer-only, if gains vanish on separated constructions, or if purported evidence checks accept wrong quantities/roles through simple counterexamples. Any incorrect acceptance must be reported; a favorable average cannot erase it. An apparent gain with lower coverage must be compared at the same acceptance budget. If labels are uncertain, report a sensitivity analysis rather than choose labels to favor the method.

Passing these gates would establish a bounded empirical result, not field-wide novelty or guaranteed publication. A discovery claim still requires an explicit closest-method difference and evidence that the result is not a known consequence or benchmark artifact.

## Work remaining before compilation

1. Complete the targeted literature expansion and select or reject a specific contribution.
2. Implement only the justified extension in a new version; audit its assumptions and counterexamples.
3. Freeze the specification, corpus partitions and protocol before evaluation.
4. Run the controlled baseline comparisons and error/coverage/resource analyses.
5. Reproduce from archived inputs, review claim-to-evidence links, resolve citation/version/license questions, then prepare the manuscript outline and figures.

If the contribution fails, retain a reproducible negative finding or choose a different research question. Adding scale or a more impressive title will not substitute for evidence.
