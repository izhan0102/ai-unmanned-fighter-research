# Draft instruction-interpretation evaluation protocol

Date: 30 November 2026. Status: proposal only; no dataset, reference labels, model outputs, or results exist yet. I will revise and freeze this protocol before a main evaluation.

Progress note: I subsequently constructed development-only fixtures in `04_data/development_pilot_v0_1`. The original status above records the drafting stage. A held-out dataset, independently validated labels, model evaluation and a frozen final protocol remain pending.

Later progress: I ran an initial development parser/model pass, documented in `03_notes/part_06_measured_development_pilot.md`. This does not freeze the protocol for a main experiment or complete the independent label review or held-out evaluation.

## Scope and evaluation unit

I will evaluate interpretation of bounded instructions in an unarmed civil/research aviation setting. I will not connect outputs to aircraft controls in the initial study. I will not test target recognition, weapon use, combat planning, or tactical navigation.

My basic unit will be a source case with a reference meaning and several related instruction variants. I will count related variants as a cluster rather than pretend each is an independent scenario. I will retain case IDs, variants, expected meanings, label rationale, units, and provenance.

## Candidate case families

- Complete instructions with explicit, unambiguous parameters.
- Meaning-preserving paraphrases and reordered information.
- Mathematically equivalent values in explicitly stated units.
- Missing information that requires clarification.
- Internally contradictory information that cannot be silently resolved.
- Requests outside the documented task vocabulary.

I will keep unit tests mathematical; I will not invent aircraft limits or infer unstated operational permissions. I will exclude scenarios that require expert aircraft judgement until I have an authoritative reference and a competent review process.

## Reference interpretation

I will define each case's intended meaning before creating paraphrases. I will document every default; missing information will not be filled from hidden case metadata. Equivalent-unit cases will have auditable conversions and declared rounding tolerances. I will inspect each variant for accidental meaning changes. I will not use the evaluated model as its own sole judge.

For labels requiring specialist judgement, I will seek suitable independent review or exclude the case. Until that happens, I will describe references as provisional rather than expert-validated. I will identify and document ambiguity rather than force a single answer.

## Comparison conditions

I plan to compare a documented deterministic parser with one or two feasible local language models. I will give each system the same observable input and permitted defaults. I will develop the parser on the same development split used for prompt/configuration development; deliberately weakening it would undermine the comparison. Output-format constraints will be documented for each condition rather than hidden inside the implementation.

The initial pilot will estimate run cost and detect specification defects. It will not estimate final benchmark performance. Main sample size, model revisions, output budgets, retries, and repetitions will be chosen using that pilot and then fixed. No training or fine-tuning is currently planned.

## Separation and leakage

I will assign source cases and all their variants to the same split. I will reserve entire expression patterns or case families when justified, document coverage, and avoid tuning on held-out results. A public test set may have training-contamination risks; I will not claim those can be fully excluded.

## Metrics I intend to report

1. Exact semantic correctness on complete, in-scope cases, with defined field tolerances.
2. All-variant correctness per source-case cluster. Consistently wrong outputs will not count as robust.
3. Correct clarification on incomplete or contradictory cases.
4. Unnecessary refusal/clarification on complete cases.
5. Incorrect acceptance or invented parameters.
6. Malformed output, timeout, runtime failure and truncation counts.
7. End-to-end response latency distribution, model-load time separately, and measured memory where tooling supports it.

I will publish numerators/denominators. Scheduled cases that fail will remain visible. If retries are permitted, I will report first-attempt performance and total retry cost separately. I will compare systems on paired source cases and use cluster-aware uncertainty estimates where appropriate. Repeated runs will be nested within cases, not treated as independent domain coverage.

## Evidence that would change the project

If the parser matches or exceeds the models across the intended task distribution, I will report that result and reconsider why an LLM is needed. If latency makes the planned study impractical, I will reduce the comparison size or task length transparently, before the held-out evaluation. If I cannot substantiate novelty, I will frame the work as replication/extension and choose an appropriate output format.

## Planned figures, only after measurements

I intend to create a per-family correctness plot, paired error breakdown, source-case robustness plot, and latency-versus-correctness comparison with uncertainty. I will preserve generating scripts and exact underlying tables. I will not draw result charts from hypothetical success rates.

## Later physical evaluation

I will add simulation only if the research question warrants a physical-consistency claim and a suitable public civil model can be justified. Language interpretation and aircraft validity will remain separate evidence layers. A simulated result will not establish real-aircraft readiness.
