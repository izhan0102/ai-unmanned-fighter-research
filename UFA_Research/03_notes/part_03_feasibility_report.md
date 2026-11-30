# Part 3 - initial feasibility and novelty screen

Date: 30 November 2026. Verdict: feasible to investigate a narrow unarmed aviation instruction-evaluation study; not yet justified as a novel research contribution. No simulator, AI agent, or control integration has been built. No model benchmark has been run.

## 1. Prior art changes the starting point

P09 - Yuan et al., AeroCopilotBench: Safety-Gated Evaluation of LLM Agents on Aircraft Emergency Procedures in an Executable Cockpit. arXiv:2608.16349v2, revised 27 September 2026. Abstract/title and initial framing screened; 21-page PDF archived. Covers procedure execution, safety constraints, task completion, and repeated-run consistency. Therefore an aviation LLM benchmark or checking task completion alone is not new. A procedural cockpit environment does not, by itself, establish flight-dynamics validation. Full methods/artifact review pending. https://arxiv.org/abs/2608.16349v2

P10 - Ferrag et al., alpha^3-Bench: A Unified Benchmark of Safety, Robustness, and Efficiency for LLM-Based UAV Agents over 6G Networks. arXiv:2601.03281v1, 1 January 2026. Abstract and selected search hits screened; 20-page PDF archived. Addresses conversational UAV evaluation, network-related variation, and efficiency. A generic claim that delay or resource cost was previously ignored is not defensible. Determine how its generated conversational conditions relate to physical simulation before comparing results. Full methods review pending. https://arxiv.org/abs/2601.03281v1

P11 - Hou et al., Hierarchical Safe and Robust UAV Path Planning Based on Large Language Models. Aerospace 13(10), 927, 12 October 2026. Publisher abstract, selected results, limitations, conclusion, and data-availability passages screened; no PDF archived. Already combines language interpretation with deterministic validation/planning. Reports a stronger deterministic baseline on its template-derived benchmark. Its stated evaluation is 2D geometric computation, without vehicle dynamics, tracking constraints, or flight tests; data are not public. These limitations motivate investigation but do not prove an unanswered problem across the literature. https://doi.org/10.3390/aerospace13100927

P12 - Ramos Silva & Burke, An LLM-Agnostic, MAVLink-Based Drone Command and Control Interface and Agentic Harness Using the Model Context Protocol. arXiv:2601.15486v3. Abstract-level discovery only; no technical implementation reviewed or archived. Establishes overlap with language-mediated drone interfaces and command validation. Merely connecting an LLM to aircraft software is not a new contribution. https://arxiv.org/abs/2601.15486v3

Search scope: targeted primary-source search for LLM aviation benchmarks, language-guided UAV evaluation, public simulation, local inference, and terrain APIs. This is not a systematic review or an exhaustive novelty assessment. Preprint indexing is not proof of peer review or independent reproduction. Publication/revision dates above are distinct from search-engine crawl dates.

## 2. Recommended direction remains conditional

Investigate a reproducible evaluation of small local models versus a deterministic parser on a bounded non-weapon aviation instruction task. Report semantic errors, appropriate requests for clarification, false acceptance/rejection, repeatability, and actual resource use separately.

Potential value is a well-grounded open evaluation and independent replication, not an assumed new algorithm. We must first determine whether prior papers already provide equivalent tasks, baselines, hardware analysis and reusable artifacts. Do not claim that using a laptop or publishing a CSV establishes novelty.

## 3. Public simulation feasibility: engine versus aircraft

S01 - JSBSim's official manual describes a data-driven six-degree-of-freedom dynamics framework, with separate aircraft models and visual integration. It is a candidate for later civil-model evaluation. Availability of an engine and model files is not evidence that a selected aircraft's aerodynamic/propulsion data reproduce a real aircraft. No model, release, or licence inventory has yet been selected/pinned. https://jsbsim-team.github.io/jsbsim-reference-manual/preface/

S02 - NASA's Check-Cases for Verification of 6-Degree-of-Freedom Flight Vehicle Simulations provides a numerical verification reference, screened at catalogue/abstract level. Matching equations-of-motion check cases helps test software behaviour; it does not validate a specific aircraft's aerodynamic data. Full report/check-case suitability review pending. https://ntrs.nasa.gov/citations/20150001263

For any later model, require provenance, licence, parameter sources, units, reference frames, supported flight conditions and independent comparison evidence. Do not fill missing coefficients with guesses and call the result a faithful fighter model. A published maximum speed, mass and wingspan cannot uniquely determine a complete model.

## 4. Local computation: measured inventory versus estimates

The execution host reports LENOVO model 82KU, Ryzen 7 5700U, AMD Radeon graphics and approximately 13.85 GiB visible physical memory. The user's stated machine has 16 GB installed. Do not assume the model label matches the user's marketing name, or that all visible memory is available to inference; shared graphics and the operating system consume resources. No GPU-acceleration capability or inference speed was verified.

S03 - The official Qwen3-4B model card identifies a 4.0B-parameter model, Apache-2.0 licensing, and local-runtime support. It is an illustrative candidate, not the selected model or a claim that it runs fast enough here. https://huggingface.co/Qwen/Qwen3-4B

S04 - llama.cpp is a candidate local inference project; repository identity and licence were screened. Build/backend compatibility, model format, exact revision and measured behaviour remain to be checked. No runtime or weights were installed. https://github.com/ggml-org/llama.cpp

Theoretical weight payload is P*b/8 bytes for P parameters represented at b bits each. At exactly 4.0 billion parameters, idealised 4-bit payload is 2.0 GB (1.863 GiB), and 16-bit payload is 8.0 GB (7.451 GiB). These are calculations, not model download sizes or peak RAM measurements. Quantisation metadata, mixed-precision tensors, context cache, runtime buffers and other applications increase requirements. Model family, configuration and actual files matter. Throughput cannot be inferred from parameter count or memory capacity.

## 5. Sample-size calculation before making reliability claims

For n independent, representative Bernoulli trials with zero failures, a one-sided exact 95% upper confidence bound is p_upper = 1 - 0.05^(1/n). Solving this for an upper bound at most 1% requires at least 299 zero-failure trials; for at most 0.1%, at least 2995.

This is a planning calculation, not a reliability result. Repeated prompts on a small fixed scenario pool, related tasks, or correlated runs do not automatically meet the independence/representativeness assumptions. The selected test distribution determines the scope of any probability statement. A benchmark cannot establish real-world aviation failure rates from this formula alone. Reproducible calculations and outputs are saved separately.

## 6. Geographic scenery is deferred

S05/S06 - Google's Map Tiles policy requires attribution and its API has usage/billing terms. Do not assume unrestricted offline mirroring or redistribution of imagery in the repository. No API account was created, key requested, tiles downloaded or paid usage incurred. https://developers.google.com/maps/documentation/tile/policies ; https://developers.google.com/maps/documentation/tile/usage-and-billing

Geographic rendering is optional late-stage presentation. It does not create validated terrain collision geometry, weather, aircraft performance or sensor ground truth. Start any eventual research benchmark with explicit, reproducible reference data; assess scenery separately after choosing the experiment.

## 7. What is actually complete

Completed: provisional brief; overlap screen; two versioned literature downloads; supporting-source register entries; local hardware inventory; reproducible memory/statistical planning calculations; decision gates.

Not complete: novelty assessment; full P09-P11 methods review; artefact/licence verification; model selection; local inference measurement; dataset; physical model; simulator; experiments; research findings.

Next deliverable: a methods-level comparison of the closest work and a narrowed gap statement. Only then freeze the research question, dataset design and evaluation plan. The simulator and geographic interface remain deferred.
