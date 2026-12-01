# Source-span evidence falsification protocol v0.1

Date: 1 December 2026. Offline fictional metadata only. No aircraft command, model training, human validation or natural-language proof is performed.

## Question

Can checking literal source occurrence, dimension and exact unit arithmetic justify accepting an interpretation beyond a complete deterministic input recognizer? This is a falsification study of an intentionally limited mechanism, not a proposed novel solution. The literature search already rules out claiming the general producer/certificate/checker pattern or constrained parsing as new.

## Mechanism and expected limitations

The candidate supplies a valid existing output record and character spans for site, duration, height, reference and a directive. The checker validates offsets, complete lexical boundaries, identity strings, quantity dimensions and conversions using rational arithmetic (60 seconds per minute; 381/1250 metre per foot), with the existing 1e-6 output tolerance. It returns `evidence_consistent`, never `meaning_verified`. Role names in the certificate remain assertions. Negation, quotation, temporal role, conflicts and residual text are not interpreted. Non-record outputs are unresolved. No full-parser import is used in this checker.

For fair offline comparison only, treat `evidence_consistent` as a hypothetical acceptance gate. Any semantically wrong interpretation that passes falsifies the claim that this mechanical evidence suffices. A combined gate additionally requires frozen v2.4 agreement; it cannot extend that recognizer's coverage. Also run recognizer-only, schema-only and abstain-all. Authored candidate pools are not model-output prevalence estimates.

## Data and freeze

The generator must not import any subject checker or scorer. Four canonical development inputs support implementation checks. Challenge construction families are paraphrase, negation, quoted directives, historical/current duration, excluded/current site, conflicting durations, historical/current reference and historical/current height. Four declared numeric/site contexts per family give 32 challenge inputs. Each has a reference candidate, an arithmetic mutation and, when different, a literal-supported wrong interpretation. References are authored/construction-defined policies, not independently adjudicated language truth. Family separation applies to newly authored development versus challenge fixtures, not prior project knowledge: negation/conflict concepts are already familiar.

Freeze checker, adapter, generator, runner, tests, this protocol and fixture bytes before challenge execution. Record hashes. Do not tune after inspecting challenge results. A later repair receives a new version; these challenge cases become development if used for repairs.

## Model comparison and compute gate

Replay existing 36-case raw JSON model outputs separately for both models. Automatically attach first matching spans with the same deterministic adapter; explicitly label these post-hoc certificates. This is not evidence that a model can generate certificates. Keep original prompts, outputs and scores unchanged. Do not combine authored-candidate results with model-output results. No certificate-generation or constrained-generation LLM condition is implemented in this falsification experiment; no claim about those conditions is permitted.

As specified in Part 20, do not run a long fresh inference study if simple counterexamples already defeat the mechanism. Mechanical acceptance of an incorrect candidate is sufficient to stop promotion; document this failed gate rather than hide it behind a larger run. Existing model timing/resource measurements remain contextual, not new condition timings.

## Outcomes

For each split, family and method record accepted correct, accepted incorrect, correct withheld, total, accepted fraction and conditional error (null for no accepted candidate). For recognizer-only count per unique input, separately from candidate selection. Archive per-row decisions and source spans, every false-acceptance counterexample, and repeated-block offline timing. Do not treat correlated template variants as independent population samples or derive population confidence bounds. Do not present checking time as full LLM latency or worst-case execution time.

The mechanism fails as semantic verification if any wrong candidate is evidence-consistent. Reject a claimed useful extension if added correctly accepted inputs are accompanied by unaddressed wrong acceptance. This is an explicit rejection criterion, not a guarantee of certification or publication.
