# Part 19 — What the architecture actually establishes

Research date: 1 December 2026. This is a source-code-derived limitation and a replay of existing evidence, not a new theorem or an independent validation.

## The missing recognizer-only comparison

Let F(x) be the current deterministic recognizer's complete interpretation when input x is covered, and undefined otherwise. Let M(x) be the model output. The checker first requires valid output structure, then coverage by F, then agreement with F under the existing scoring rules. It does not repair M or accept an uncovered instruction.

Consequently the released-input set is a subset of the recognizer's covered-input set. For covered inputs the recognizer already provides the status, record fields and reason codes against which the model is checked. Agreement is semantic according to the existing scorer, including its numerical tolerance; it is not necessarily byte-for-byte JSON identity. This is a consequence of the implementation, not a proof that F is correct about unrestricted English.

In this architecture an LLM cannot extend released coverage beyond F. It can agree, disagree, produce invalid output, or fail; agreement adds no demonstrated interpretation capability on covered inputs. Calling two agreeing components independent corroboration would be misleading because F is the deciding reference. Other possible benefits, such as interaction quality, are not measured here.

## Observed development comparison

The archived v2.4 development replay has 36 original instructions. F covers 27 and agrees with all 27 provisional references. The 4B model plus checker releases 26 correct interpretations. The remaining covered instruction is D006-V3: F identifies the single-site conflict while the model selects one site. Nine correctly answered model cases remain outside F's coverage and are withheld.

Thus recognizer-only interpretation has 27 reference-agreeing covered answers versus 26 released correct answers for the checked 4B configuration on these visible cases. This is not a general parser-versus-LLM ranking: the parser was developed with access to the cases and the references share authorship. It is enough to show that these data do not establish a benefit from adding the LLM to this checker.

The 390 construction-defined stress inputs all agree with F; that shows consistency on a known finite construction. The 1,290 rejected wrong candidates are authored mutations, not sampled model failures. Their rejection does not estimate future model error rates. The 120 boundary strings are unresolved under the declared policy, not independently proven uninterpretable English.

## Claim boundaries

The accompanying claim ledger ties each claim to evidence and a next falsification step. Supported claims concern the particular recorded outputs, finite recognizer behavior, resource observations and reproducibility. Unsupported claims include novelty, independent intent correctness, calibrated confidence, general absence of errors, and aircraft feasibility. Earlier reports remain as dated records; this audit governs current interpretation of their results.

I will not turn the current zero-error selective result into a safety guarantee. Recognizer error can cause false agreement, as the original parser probes already demonstrated. Nor will I remove negative findings to improve a future paper's story.

## Decision

The current contribution status is exploratory engineering evidence and an architectural limitation. The next useful question is whether candidate-dependent evidence checking can add correctly interpreted inputs beyond a complete deterministic recognizer while exposing mistakes in copied quantities, negation and role assignment. That question requires a separate checker and evaluation, not a silent change to frozen v2.4. Part 20 sets out the decision gates; it makes no novelty claim.
