# Failure audit and bounded metadata validation

Date: 30 November 2026. I replayed the saved JSON-only Qwen3-0.6B responses. I did not run inference again, repair outputs or change references. Independent review remains unavailable, so all reference-based conclusions remain provisional.

## What the checks actually do

`metadata_validation.py` first checks the response contract using the frozen scorer: permitted keys, types, statuses, reason-code vocabulary and positive finite numeric fields. It rejects code fences rather than extracting their contents. This is a structural check, not evidence of correct interpretation.

For a contract-valid output, the validator interprets the original instruction using the existing bounded parser, then compares status, reason codes and normalised record fields. Numeric comparison uses the existing absolute tolerance of 0.000001. A mismatch produces a flag; the validator does not repair or replace the answer. If the parser cannot interpret the instruction, the result is unresolved rather than an agreement. None of these decisions is a flight approval or an instruction to execute anything.

The validator itself does not load reference labels, family labels or saved expected answers. The audit script loads references after the replay to measure agreement. This runtime separation does not undo development exposure: the parser was developed using these cases and already matches their provisional labels. Reusing it as a checker is not an independent semantic oracle.

## Saved replay results

| Outcome | Responses |
|---|---:|
| Agrees with the development parser | 13/36 |
| Contract-valid, but disagrees with the parser | 15/36 |
| Violates the output contract | 8/36 |
| Unresolved parser coverage | 0/36 |

All 23 reference-incorrect responses are flagged and none of the 13 reference-correct responses are flagged on these fixtures. This follows from agreement with the already fitted parser and the shared scorer. It is not evidence of general error-detection performance, a new algorithm or a benefit from adding an LLM to the parser.

## Concrete saved failures

| Case | Saved behaviour | Check and limit |
|---|---|---|
| D003-V1 | Assigns 5 seconds when the duration unit is explicitly missing | Parser requests clarification; an allowed numeric type alone cannot detect the invented unit |
| D004-V1 | Supplies AGL when the height reference is unspecified | Parser requests clarification; checking that AGL is a permitted enum is insufficient |
| D005-V1 | Chooses 300 seconds from simultaneous exact requirements of 5 and 6 minutes | Parser flags distinct normalised durations; general revision/precedence language is outside this demonstration |
| D007-V1 | Uses `explicit_no_record` as the status | Contract validation rejects the status; the reason code belongs in a different field |
| D009-V2 | Supplies CHARLIE when no site is given | Parser requests the missing site; enum validity does not establish support in the instruction |
| D010-V1 | Converts 50 feet to 15.0 metres | Exact conversion is 50 × 0.3048 = 15.24 metres; absolute error is 0.24 metres |
| D010-V3 | Copies 50 into the metre field for an input in feet | The expected metadata conversion is 15.24 metres; absolute error is 34.76 metres |

These are individual observed outputs, not evidence of a universal model failure mechanism. Full instruction text, raw outputs, expected JSON, differences and flags are retained in `case_audit.json`. Reference-difference counts are nonexclusive; I do not add overlapping status and reason-code errors as if they were different responses.

## Remaining limitations and direction

The regex parser has bounded vocabulary and number support. Unsupported language can either raise an error or be misinterpreted; coverage errors are not guaranteed to announce themselves. The model and checker can agree and both be wrong. The current checker does not prove that every clause or every numeric expression was understood, and it does not check terrain, vehicle dynamics or operating permission.

Seven software checks exercise malformed output, unsupported interpretation, unit/reference disagreement, explicit non-creation and missing-reference invention. Those checks are development fixtures, not independent semantic validation. The replay has no new model latency or memory measurements.

The next useful experiment is a separately specified larger-model comparison on these same development cases, followed by explicit coverage probes for the checker. A larger model's better score, if observed, would still require justification of research value and unseen evaluation. With no independent reviewer available, I can compile an exploratory reproducible study and clearly state its limits; I cannot claim independent verification.
