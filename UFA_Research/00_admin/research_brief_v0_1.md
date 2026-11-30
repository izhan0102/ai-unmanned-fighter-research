# Research brief v0.1 - scope and decision gates

Date: 30 November 2026. Status: provisional research direction; novelty NOT established. This is planning and evidence screening, not a paper draft or an implemented system.

## Researcher and resources

Independent second-year CSE student, comfortable with Python/mathematics but new to research. User reports a Lenovo IdeaPad Slim 3 with 16 GB memory and 512 GB storage. No deadline or publication venue fixed. Use modest local resources, public evidence, and reproducible experiments. Do not buy equipment or subscribe to services at this stage.

The broader motivation is unmanned aircraft and limitations discussed in fighter-aircraft literature. The implemented contribution, if feasible, will concern unarmed civil/research aviation instruction interpretation and evaluation. It will not develop enemy recognition, target selection, weapon use, combat manoeuvring, or fighter performance optimisation. Public fighter specifications do not establish a validated aircraft model.

## Candidate research question

For a bounded, unarmed aviation instruction-interpretation task, how do small local language models compare with a deterministic parser on semantic correctness, appropriate clarification/refusal, repeatability, and measured resource use?

Possible extension, only after prior-art review: evaluate separately whether language-correct outputs satisfy the assumptions of a selected public civil-aircraft model. Do not conflate syntactic validity, task validity, model consistency, and real-world feasibility. Aircraft-model selection and flight simulation are deferred.

This question is intentionally provisional. Existing studies already address aviation agents, validators, network robustness, and repeatability. Local execution or adding a validator is not automatically a novel contribution.

## Working hypotheses, not findings

- H1: Some model outputs will be syntactically valid but semantically incorrect. This is already a known general concern; our contribution would require a justified new evaluation setting or replication result.
- H2: On genuinely varied instructions, a small language model might improve coverage over a deterministic baseline, but may also introduce erroneous acceptance or unnecessary rejection. Either outcome is admissible.
- H3: Resource use, runtime configuration, and output length may materially affect practical evaluation cost on the available machine. No throughput or latency claim exists yet.

## Candidate contribution

An openly reproducible evaluation dataset/protocol, comparison against a meaningful conventional baseline, and a documented error/resource analysis for a carefully justified task. This may become a replication/extension study rather than a new algorithm. A negative finding is acceptable. Publication suitability depends on eventual evidence and venue; acceptance is not promised.

## What must exist before experiments

1. A prior-art comparison showing which exact question remains unanswered or warrants independent reproduction.
2. A narrow task definition with an explicit allowed domain. Avoid open-world realism claims.
3. Independent reference answers and an error taxonomy; the evaluated LLM must not be its own sole judge.
4. Development/test separation by scenario family or language pattern, not only random row splitting. Do not tune on held-out test failures.
5. A meaningful parser baseline and clearly defined LLM comparison settings.
6. A fixed evaluation protocol: versions, prompts, decoding configuration, context/output caps, handling of malformed outputs and timeouts, repeated runs, and all exclusions.
7. A sample-size and uncertainty plan appropriate to the intended claim. Repeated samples of a single scenario do not constitute independent coverage of diverse scenarios.
8. A hardware/runtime feasibility measurement before a large experiment. No model weights or inference runtime have been installed for this step.

## Decision gates to compilation

Gate A - evidence: read the closest papers' methods and limitations; verify artifact access and relevance. Reject or narrow duplicated questions.

Gate B - feasibility: establish usable data and licences; measure one small model; establish that reference answers and baselines are reproducible. Revise scope if local execution is too slow.

Gate C - protocol: freeze metrics, test split, comparisons, and error categories before the main evaluation.

Gate D - results: run the agreed study; retain failures; quantify uncertainty and threats to validity. Do not select only favourable runs.

Gate E - physical consistency, if needed for the claim: assess a public civil model's provenance and valid domain; verify its numerical behaviour and distinguish that from aircraft validation. Simulation is late-stage validation, after the research question and method are settled.

Gate F - compilation: evidence-linked outline, user-authored text with research assistance, reproducible tables/figures, bibliography and appendix, target-template rendering and final checks.

## Immediate next work

Full methods comparison of P09, P10, and P11, then a revised gap statement. Today establishes overlap and feasibility questions; it does not claim to have completed that detailed comparison. The earlier detailed P01-P03 reading remains pending and will be scheduled according to the selected question.
