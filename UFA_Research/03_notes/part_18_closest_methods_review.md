# Part 18 — Closest methods and what remains different

Research date: 1 December 2026. Status: targeted full-text comparison, not a systematic review or a novelty certificate. I retain the earlier abstract screen as a historical record and supersede its reading-depth status here. The six PDFs contain 77 pages in total; I do not claim to have read every reference and appendix page. Original PDFs, page-labelled extractions, bibliography records, selected page renders and acquisition hashes are archived separately.

## P18: PICARD (2021)

Primary source: https://aclanthology.org/2021.emnlp-main.779/ — PDF pages 1–5 reviewed; selected pages 3 and 5 visually checked. References on pages 6–7 were not a substantive reading target.

PICARD incrementally rejects inadmissible generated SQL tokens during beam search. Its modes progressively add lexical, syntactic and schema/scope guards. These checks concern the generated program; they do not independently establish the meaning of an arbitrary natural-language request. The experiments use fine-tuned T5, Spider and CoSQL. Page 5 separates database-content-assisted results from schema-only results; page 3 distinguishes exact match, execution and test-suite execution, including their limitations. Its finalization-only ablation is not equivalent to filtering an already completed beam, as the page-5 footnote explains.

My inference: I cannot claim that adding a parser or schema guard to an LLM is new. My current checker operates after generation and fully parses a restricted input language, a different implementation boundary, but a difference alone is not a contribution. A metadata implementation is not a reproduction of PICARD's SQL experiments.

## P19: Synchromesh (arXiv v1, 2022)

Primary source: https://arxiv.org/abs/2201.11227v1 — methods/results pages 2–9 and appendices pages 12–15 reviewed; selected pages 5 and 7 visually checked. Remaining appendix illustrations were only partially inspected. The archived version is explicitly v1, not an assertion about all later revisions.

The framework combines learned retrieval of semantically similar examples with constrained semantic decoding. Completion engines enforce target-language syntax and context-dependent restrictions, including scope and types. Appendix implementations also restrict literals and use domain heuristics. Correctness of enforced constraints is distinct from recovering user intent. The experiments distinguish validity, exact/execution agreement and AST distance across SQL, Vega-Lite and SMCalFlow. Vega-Lite retrieval experiments are omitted because the data structure would permit leakage; that omission matters when interpreting the result table. Appendix F describes bounded rejection/correction for the historical API.

My inference: context-aware semantic constraints and combining neural generation with conventional checks already have close precedent. Our post-generation input recognizer has not shown a benefit over this family or over recognizer-only interpretation. Historical remote-model results cannot be ranked against our laptop timings.

## P20: CheckList (2020)

Primary source: https://aclanthology.org/2020.acl-main.442/ — methods pages 2–3 and study/discussion pages 7–9 reviewed; matrix/study pages 4 and 8 visually checked. Other examples were inspected selectively.

CheckList crosses linguistic capabilities with minimum-functionality, invariance and directional-expectation tests. Templates and perturbations systematically expose behavior beyond aggregate benchmark accuracy. Its user study uses 18 participants, three conditions and a two-hour task; only minimum-functionality tests are included in that study. Table 4 reports tests, cases, capabilities and perceived severity, not a universal model-accuracy improvement. The discussion treats behavioral tests as complementary to ordinary evaluation.

My inference: our template expansion, negation probes, unit changes and meaning-preserving variations are established testing ideas. Our tests are white-box and share an author with the implementation; I must not inherit CheckList's external user-study evidence or describe our synthetic construction as independent evaluation.

## P21: The Art of Abstention (2021)

Primary source: https://aclanthology.org/2021.acl-long.84/ — pages 2–9 and appendix page 12 reviewed; pages 3 and 5 visually checked.

This work evaluates selective NLP classification using confidence ordering, risk–coverage curves and reversed-pair proportion, with error regularization and several confidence estimators. Coverage and conditional error are separate quantities. The task setting is classification rather than full program interpretation. GLUE development labels serve as evaluation labels where hidden test labels are unavailable. The no-answer experiment's Acc* uses evaluation gold to optimize a parameter; page 8 explicitly frames this as an oracle upper bound.

My inference: abstention and plotting error against coverage are not inventions of this project. Zero observed released errors is incomplete without the withheld-correct count and denominator. Neither a confidence threshold selected on evaluation gold nor an oracle upper bound would be a deployable result in our study.

## P22: Calibrated Interpretation (2023)

Primary source: https://aclanthology.org/2023.tacl-1.69/ — body pages 2–13 reviewed; pages 4 and 13 visually checked. Reference pages 14–19 were not substantively reviewed.

The study examines confidence calibration in semantic parsing across task-oriented dialogue and SQL, multiple model families and several confidence aggregation choices. It distinguishes token evaluation with gold prefixes from sequence evaluation, and confidence estimation from constrained decoding. Exact and execution agreement have different weaknesses. Data preprocessing/splits and confidence-defined challenge subsets matter. Page 13 limits the evidence to the evaluated English datasets, domains, architectures and calibration measures, and warns against broad conclusions from a few settings.

My inference: the local 4B configuration outperforming our smaller configuration on 36 visible cases does not establish better calibration, generalization, or a parameter-count effect. We currently have no calibrated probability score. A binary grammar-agreement decision must not be advertised as calibrated confidence.

## P23: Did You Mean...? (2023)

Primary source: https://aclanthology.org/2023.emnlp-main.159/ — body pages 1–6 and appendix pages 8–9 reviewed; pages 4 and 6 visually checked. Reference page 7 was not a substantive reading target.

The method uses confidence to trigger presentation of a natural-language gloss, with user acceptance and optional reparsing. Its study samples 100 low-confidence predictions, stratified into confidence bins; table-1 risks and coverages describe that selected sample. Three judgments per item and majority decisions address disagreement. A separate intervention simulation uses gold information. The appendix identifies leakage in a gold-program glossing comparison. Page 6 explains that generated glosses can be unfaithful and users can misunderstand them.

My inference: clarification, confirmation and trading coverage against errors are substantial prior art. Replacing real users with an LLM judge would not reproduce the human evidence. We cannot claim an independent intent oracle by generating and accepting our own paraphrases.

## Artifact availability and comparison limits

I verified repository metadata and pinned current default-branch commits for ServiceNow/picard (the paper's ElementAI URL redirects), marcotcr/checklist, castorini/transformers-selective, esteng/calibration_miso and esteng/calibration_metric. The paper explicitly links the first four and the calibration metric package. Metadata JSON includes the observed commit, license metadata and README location. Availability is not a code audit or an experimental reproduction: no third-party implementation was executed. For Synchromesh and DidYouMean, a separate author-verified implementation was not located in this targeted pass; this does not establish that none exists. The calibration repository must not automatically be labelled a DidYouMean implementation.

## Decision

I have an inspectable engineering study with observed failure cases and versioned fixes. I do not yet have evidence of a novel method. Full input consumption is a useful implementation condition, but formal input recognition also has older precedent (the prior S13 lead remains to be reviewed). The decisive missing comparison is recognizer-only interpretation. I record that comparison in Part 19 before proposing further model experiments in Part 20.

This archive concerns fictional unarmed survey metadata. It supplies no evidence about aircraft dynamics, flight control, combat identification, targeting or weapon use.
