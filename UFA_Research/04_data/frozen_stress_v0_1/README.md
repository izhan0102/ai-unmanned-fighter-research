# Finite construction stress set

I generated this after the v2.4 source freeze and before the stress execution, under `00_admin/frozen_stress_protocol_v0_1.md`. It is synthetic, constructed with knowledge of the grammar, and not independently annotated natural language.

`inputs.jsonl` contains 510 unique instruction strings; `references.jsonl` holds construction-defined meanings, boundary policies, symbolic parameters and all context memberships. `candidates.jsonl` contains 1,800 authored responses, not model outputs. The source generator imports no checker and uses Decimal unit arithmetic; the evaluator cross-checks quantities using Fraction. This does not independently validate template semantics.

There are 390 labelled cases and 120 boundary cases. Boundary reference JSON is null and must not be counted in semantic accuracy. Deduplication removes 66 of 576 raw combinations; `provenance.json` records raw/unique family counts, exact-development-string exclusions (none) and hashes. Context reuse, known constructions, chosen mutations and common authorship limit interpretation even though no instruction exactly matches earlier development text.

Do not overwrite this set or tune the frozen version while calling this its original evaluation. Later use for fixes makes it development material. The finite clean result does not establish arbitrary-language correctness, novelty, operational performance or an LLM benefit.
