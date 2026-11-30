# Gate before an unseen evaluation

Date: 30 November 2026. This is a design proposal, not a frozen main-study protocol. I have not generated or reserved an unseen dataset. The existing 36 examples and every paraphrase developed while inspecting their results remain development material.

## Question and scope

I propose testing whether the current conventional parser and the current JSON-only local model generalise to independently authored instructions for the same fictional metadata contract. My question concerns interpretation, not aircraft design, physical feasibility or flight approval. I do not yet have evidence that this bounded task warrants a novel research-paper claim; a replication or student methods report remains a valid outcome.

## Required decisions before collecting test answers

- Resolve or explicitly retain the reference-review limitations. Freeze a versioned task contract, statuses, unit rules, tolerance, scorer and permitted vocabulary. Document any unsupported case before evaluation rather than changing the contract after observing a failure.
- Obtain a separate author/reviewer for candidate test instructions if feasible. Provide the contract and coverage brief, not development outputs, parser patterns or model errors. Report prior exposure honestly. New examples authored by the same assistant with access to failures are additional development material, not a credible independent test.
- Define the target distribution honestly. With no operator-language sample, describe a constructed generalisation study. Do not call it representative of pilots, aircraft or operational commands. Exclude real-place, aircraft-limit and military-engagement judgements.
- Define coverage, source-cluster count, variants per cluster, invalid/ambiguous-item handling, runtime budgets and analysis before generating predictions. Sample size is still undecided: the development results alone do not establish an adequately powered main study. Do not choose a convenient count and claim statistical sufficiency.

## Proposed separation procedure

The external author creates canonical meanings and independently checks each variant against them before model evaluation. All variants and near duplicates of a source case stay together. Keep source-case lineage and document meaning-preserving versus meaning-changing relations. Do not infer independence just because a string or number is new.

The author/custodian screens overlap with development expressions before release. This screening is not a guarantee against model-training contamination. If a case needs an unstated default or has multiple valid interpretations, resolve it before prediction or mark it unresolved under a predefined policy.

Freeze an input manifest, reference manifest and protocol with SHA-256 digests. Keep references separate from inference inputs and withhold them from the system developer during prediction if feasible. A hash records byte identity; it does not prove independent authorship, lack of prior exposure or correctness. Do not publish sealed answers to a public repository before the declared evaluation if publication would break the planned separation.

Freeze the parser, model revision, runtime, prompt, decoding configuration, maximum output, failure policy and scorer before input release. Use the development-supported parser honestly; do not weaken it. The first test pass is the evaluation. If I inspect failures and improve a system, subsequent evaluation needs a new independently authored set. Retain the first results.

## Analysis to finalise before the main pass

Report JSON parsing separately from contract validity and reference agreement, with scheduled-case denominators. Keep failure and truncation counts. Report paired system outcomes and source-cluster all-variant agreement; repeated variants are not independent samples. Define cluster-aware uncertainty and any hypothesis tests in the final protocol after choosing the sampling design, not after seeing favourable results. For constructed convenience samples, uncertainty intervals do not repair lack of representativeness.

Define response-time boundaries and separate startup. If latency comparison is a research claim, use a declared order/counterbalancing plan, consistent warmup and recorded power/background conditions. Existing sequential desktop measurements support descriptive observations only. No energy, real-time deadline or airborne-hardware claim follows from them.

## Honest fallback

If independent review or test authorship is unavailable, I can finish a transparent exploratory report with a literature review, reproducible development experiments and limitations. I must not rename development cases as held-out data or describe software-generated labels as independent human review. Simulation remains a later decision requiring its own justified civil research question.
