# Context repair v3: explicit roles and conservative coverage

Date: 1 December 2026. Development specification, not a novel method or aircraft control design. Earlier frozen span evidence and v2.4 implementations remain unchanged.

## Defect and scope

The failed checker used literal occurrence and arithmetic as a proxy for sentence meaning. This repair instead uses a complete deterministic interpretation in an explicitly restricted language. It therefore does not establish an LLM benefit. Known span-challenge fixtures are now development material; their broader `log a survey` wording is intentionally unresolved rather than silently equated with creating metadata.

## Interpretation policy

1. Retain frozen v2.4's full-input grammar and interpretation when that entire grammar recognizes the instruction.
2. Otherwise parse the entire input as a sequence of period-delimited clauses. Decimal points inside numbers are not clause separators. JSON double-quoted strings have explicit scope and escapes. No non-whitespace residual text may be discarded.
3. Exactly one active record directive is required. It is either a complete clause recognized by the existing parser, the explicit `Do not create any record` prohibition, or the unambiguous `Please log a survey metadata record ...` form. Multiple active directives, unsupported wording, unbalanced quotes and unbound annotations are unresolved.
4. Typed context clauses are: excluded site; historical duration with explicit requested-duration selection; historical reference declared not requested; historical height declared not current; an additional required duration; and a quoted-text-only JSON string. Context can precede or follow the active clause. Context values never fill missing requested fields.
5. Historical quantities are dimension-checked and kept with their role and source span. They are not active values. Explicit not-current height/reference assertions contradicting the active literal value are unresolved. A bare earlier/current value without an explicit supported role clause is unresolved.
6. An excluded site remains an exclusion constraint; choosing it yields the existing `site_conflict` clarification. Additional required durations join the active duration constraints; unequal values yield `duration_conflict`, equivalent quantities do not. A `both durations ... neither replaces` assertion requires exactly two duration constraints. Multiple simultaneous issues without an existing output-contract reason remain unresolved.
7. The active directive's negative polarity produces `no_record` only after all clauses are recognized and bound. A quoted directive has no active polarity. An unsupported tail after a prohibition cannot be ignored to manufacture coverage. Non-positive quantities and unsupported units remain unresolved.
8. For a positive instruction, recompute the existing interpretation from active quantities, sites and exclusions only. Historical and quoted contents do not become active values. All new clauses retain original offsets and audit roles. This is a bounded grammar, not a proof of unrestricted English meaning.

## Candidate checking and unsupported input

The candidate checker first validates the unchanged output contract, then requires a covered interpretation and agreement under the existing scorer/tolerance. It never repairs the candidate. Uncovered inputs are unresolved and produce a non-executing clarification request listing explicit structured fields. No guessed value, automatic model answer, or fallback aircraft command is supplied. The clarification request is a research artifact, not an implemented human study or aircraft interface.

## Evidence plan

Repair the known failures in development and retain all earlier tests. Before a separate composition/contrast evaluation, freeze code, dependencies, protocol, generator, fixture inputs and construction labels. Test actual role changes, active-versus-historical swaps, negation versus quotation, equal versus conflicting duration constraints, excluded versus selected site and unsupported tails. Preserve expected abstentions; do not count them as correct semantic answers. Shared authorship and prior knowledge remain disclosed. Do not tune the frozen candidate after evaluation; record failures and version any later repair.

An observed repair means bounded counterexamples and new specified constructions pass with useful retained answers. It does not mean all future wrong answers are excluded, that the method is novel, or that an aircraft subsystem is validated.
