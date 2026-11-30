# Validator v2 design gate, before implementation

Date: 30 November 2026. Status: proposed specification requirements, not implemented, evaluated or proven novel. This extends the fictional metadata study only. Historical contracts, parsers and results remain frozen.

## Required decisions

- Choose a small explicit grammar, including exact punctuation/Unicode normalisation, permitted numeric forms and supported clause/negation scopes. Do not imply acceptance of unrestricted English. Preserve offsets through normalisation if source spans are reported.
- Define separate meanings for supported complete instructions, missing information, contradictions and unsupported syntax. Decide how unknown units, non-positive values, multiple omissions and height conflicts are represented before assigning new reference labels. Do not silently extend the old seven-code vocabulary.
- Require full recognition of the instruction before semantic agreement. A partial numeric match, an ignored clause or an unknown token must not produce a covered result. Complete token coverage alone is not evidence that roles or scope are correct.
- Use a typed meaning representation that records source spans and exact unit arithmetic. Keep candidate-schema validation separate from recognition, semantic comparison and abstention. Do not repair model output during primary evaluation.
- Give a distinct checker-level `unresolved` decision for coverage outside the grammar. This is different from a valid task-level `clarify` answer inside the grammar. Do not evaluate those as interchangeable successes.
- Version the implementation and output specification. Preserve the original validator and its snapshot. Test the original 36 cases, all 20 source probes and separately declared new boundary cases as development regressions. Publish lost coverage as well as fixed errors.

## Evaluation quantities to finalise

For N scheduled cases/candidates, let A mean a checker releases a candidate, and E mean it differs from the declared reference. Coverage is count(A)/N. Selective error is count(A and E)/count(A); if no candidates are released it is undefined, not zero. The accepted-error count divided by N is a different quantity and must not be labelled selective error.

Report the number of reference-correct candidates withheld, with its reference-correct denominator. Separate flags from unresolved coverage, malformed model output, transport failure and missing prediction. Compare methods at similar coverage when a threshold/selection policy permits it; do not force an artificial continuous curve from a single binary rule. A threshold may be selected on development/calibration material, never tuned to final evaluation answers.

Metrics must distinguish an authored candidate diagnostic from generated-model outputs. Multiple candidates of one instruction and variants of one source case remain clustered. Boundary cases without a complete reference policy must be resolved before primary correctness evaluation or retained explicitly outside it.

## Stopping conditions for an unsupported contribution

If full recognition only improves safety by refusing nearly every useful expression, it has not overcome the coverage limitation. If parser-only output is equally informative and less costly on the entire supported domain, report that and reconsider the LLM's role. If relevant prior art already implements and evaluates the same proposal, frame a reproduction/extension. None of these outcomes should be hidden to force a success story.
