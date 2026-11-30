# Methods comparison and revised research gap

Date: 30 November 2026. Status: targeted methods review and proposed next experiment. I have not reproduced the papers' results, completed a systematic search, or established novelty.

## What I reviewed

I examined P09's main text and protocol (PDF pp.1-9 and 14), P10's environment/generation/evaluation descriptions (pp.5-7 and 14-17), P11's setup, dataset, baselines, tables and availability statement (pp.16-22 and 29, plus publisher limitations), and P13's experimental and transfer methods (pp.5-7 and 14-15). I visually checked key protocol/results pages. This is a targeted review, not a claim that I read all 91 pages of these four documents in this batch.

## Closest approaches

### P09 - AeroCopilotBench, arXiv:2608.16349v2

I distinguish its executable cockpit state machine from continuous aircraft flight control. The model performs discrete monitoring/system tasks while a separate pilot-flying role retains continuous control. Evaluation uses 73 tasks, three runs per task, frozen criteria, and separate completion/safety measures. The manuscript promises release of environment and trajectories; I did not locate a concrete release link in the paper/search results inspected. That does not prove no release exists. This source already addresses repeatability and aircraft-specific procedural correctness; I cannot claim either as a new idea. Source: PDF pp.3-6,9,14; https://arxiv.org/abs/2608.16349v2.

### P10 - alpha3-Bench, arXiv:2601.03281v1

I found explicit modelling of network conditions and efficiency, alongside generation of complete conversational episodes and schema-validation retries. API episode-generation time is a different measurement from a local model's single-response latency. The simulated user is not a human participant. Before reusing its results, I need to reconcile episode generation, reused trajectories, and independent state enforcement against executable artifacts. The public repository lists datasets/results; its README states CC BY 4.0 for the dataset unless otherwise specified. I inspected the root inventory, not a working evaluation harness or every data file. Source: PDF pp.7,14-17; https://arxiv.org/abs/2601.03281v1; https://github.com/maferrag/AlphaBench.

### P11 - Hou et al., Aerospace 13,927

I found 500 template-derived cases, a 60/440 development/held-out split for one model's prompt adaptation, and a comparison against a deterministic parser. Table 6 reports system success of 85.0% for the parser versus 61.4% for Qwen Full. I treat these as source-reported benchmark values, not general rankings. Data are not public. Its geometric evaluation lacks vehicle dynamics/flight tests. I also flag differing Qwen Full schema/constraint/false-rejection values across Table 3, Table 6 and nearby prose; denominators and scoring versions need reconciliation. The evidence supports a need for clear baselines and auditable scoring, not an assertion that language models are always preferable. Source: PDF pp.16-21,29 and publisher limitations; https://doi.org/10.3390/aerospace13100927.

### P13 - Michelson et al., arXiv:2611.28331v1

I added this 20 November 2026 preprint because it directly overlaps the local-hardware idea. It evaluates 24 configurations on 2,000 multiple-choice questions, separates strict/permissive scoring, retains scheduled questions in the denominator, and tests selected transfers to an edge board. Its authors distinguish local screening from actual device performance. Therefore, measuring small-model accuracy and runtime on a personal machine is already represented in the literature. Its multiple-choice task differs from open instruction interpretation, but that distinction alone does not establish a contribution. Source: PDF pp.5-7,14-15; https://arxiv.org/abs/2611.28331v1.

## Claims I have ruled out

- I will not claim the first language-model aviation assistant, first validator, first small-model UAV evaluation, or first reproducibility analysis.
- I will not describe a good final score as evidence that every intermediate action was correct.
- I will not infer real-time flight suitability from text-generation latency, or edge performance from a laptop alone.
- I will not compare headline percentages across these different tasks as if they used one common benchmark.
- I will not describe public nominal aircraft specifications as a validated flight model.

## Revised candidate gap

I propose to investigate whether bounded unarmed aviation instructions retain their intended meaning under controlled language changes, with independently checked reference interpretations and complete failure accounting.

My proposed question is: **Under equivalent paraphrases, equivalent units, and missing or contradictory information, how consistently do small local models and a conventional parser produce the correct structured interpretation or request clarification?**

I would measure meaning preservation, not aircraft control or combat ability. My intended output is an interpretable benchmark and reproducible comparative analysis. Open data, modest hardware, and extra test categories are useful design choices, but I do not treat them as proof of novelty. I must still check semantic-parsing/metamorphic-testing literature and other aviation benchmarks before claiming an original gap. If the closest existing artifact already provides the same evaluation, I will reproduce/extend it rather than rename it.

## Why I would run a pilot before a simulator

I need to know whether the models provide useful semantic coverage beyond a conventional baseline. A simulator cannot compensate for unobservable reference answers, poor labels, parser bias, or leakage between paraphrases in development and test data. An instruction-level pilot is cheaper and can falsify the motivation early.

I will distinguish missing information from explicit contradiction, and both from a well-defined but out-of-scope request. I will score appropriate clarification separately from correctness on complete requests, so a system that rejects everything cannot appear successful.

## Next deliverable

I will prepare a small development-only task specification and a reference-label audit, after checking the closest semantic-consistency prior art. I will not generate a final test set or choose prompts based on test performance. The draft protocol is in `00_admin/evaluation_protocol_v0_1.md`. Simulator construction remains deferred.
