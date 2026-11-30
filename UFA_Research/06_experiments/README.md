# Metadata interpretation experiments

I use these scripts to evaluate the fictional, non-executing survey-metadata task. Model outputs are saved and scored as text; nothing is connected to aircraft controls or real logs.

## Reproduction

From the repository root, I run:

```powershell
python UFA_Research/00_admin/build_development_pilot.py
python UFA_Research/00_admin/validate_development_pilot.py
python UFA_Research/06_experiments/test_pilot_scoring.py
python UFA_Research/06_experiments/run_parser_pilot.py
```

The parser receives instruction text only. Its implementation does not open answer files, case IDs, or family labels. I developed its rules on these fixtures, so its measured score is development fit, not unseen performance. The runner opens reference answers after prediction generation. The task contract is embodied in parser rules and supplied verbatim to the model.

For the optional Windows CPU model run, I use:

```powershell
python UFA_Research/00_admin/prepare_local_pilot_runtime.py
python UFA_Research/06_experiments/run_local_model_pilot.py
python UFA_Research/06_experiments/analyse_local_pilot.py
python UFA_Research/06_experiments/plot_development_results.py
```

The acquisition script downloads about 665 MB of pinned official runtime/model files into `.local_runtime`, verifies their published hashes and avoids a global runtime installation. I do not store these large files in Git; their URLs, hashes, revision and licence metadata are archived. The model runner requires `psutil`; plotting requires `matplotlib` (local packages under `.local_runtime/plotdeps` are supported). Exact versions used are recorded in the run/figure metadata. A new model execution needs a new output directory: the script refuses to overwrite an existing run.

## Measurement policy

I fix the task contract, model revision, runtime, four CPU threads, one request at a time, 4,096-token context, 256-output-token limit, temperature zero, seed 42, no thinking, no prompt cache, no retries and no grammar constraint before the model pass. Temperature zero is not a guarantee of reproducibility across all platforms. Startup and an unrelated warmup are separate from per-response timings. This is one run on a shared personal computer, not a controlled real-time or energy benchmark.

I retain full raw model responses, transport errors and truncation flags. The strict scorer accepts one JSON object with the required fields and types, not code fences, extra prose, duplicate keys, non-finite numbers or invented fields. Missing predictions remain in the scheduled denominator. The field named `semantic_correct` in the machine-readable summary means **strict full-response contract correctness**, including valid format; it must not be interpreted as format-independent semantic accuracy.

I added the outer-fence diagnostic after noticing Markdown fences in the initial saved model responses. It removes only a fence that encloses the entire response. It does not regenerate, correct values, extract a favourable embedded answer, or replace the primary score. I label its outputs post-hoc and retain both results.

The parser supports bounded record-creation vocabulary, explicit negation, supported units/numbers, simple site conflicts and duration conflicts. It raises a recorded error for unsupported or unresolved height expressions instead of inventing a value. It is not a complete general-language interpreter; unit-test examples are also development material.

## Separate JSON-only follow-up

I specified the subsequent condition in `00_admin/json_output_condition_v0_1.md` before execution. `run_json_model_pilot.py` uses the original settings and task, adding only `response_format: {"type": "json_object"}` to measured requests. This enforces JSON syntax, not the task schema or meaning. Its unrelated warmup remains unconstrained, as in the original run. The independent run directory is `results/qwen06b_json_development_v0_1`; the runner refuses to overwrite it. `compare_json_condition.py` verifies source hashes, computes paired scores, generates the graph and writes Part 7 from saved evidence. The original runner/results stay unchanged. Any new inference pass needs a fresh output directory.

## Failure audit and bounded validator

`metadata_validation.py` flags malformed output or disagreement with the development parser, and leaves parser-coverage failures unresolved. It does not repair outputs or load reference labels. Agreement is only agreement with that parser. `audit_metadata_failures.py` replays saved JSON-only predictions, then compares to provisional references; its fixed result directory refuses overwrite. `plot_validation_audit.py` plots the saved replay counts. Seven checks in `test_metadata_validation.py` cover the prototype's failure handling. Part 9 records observed errors and the shared-parser limitation. These are development diagnostics, not independent validation.

## Approved larger-model attempt

`00_admin/prepare_larger_local_model.py` acquires the approved pinned bartowski Qwen3-4B-Instruct-2507 Q4_K_M GGUF, with whole-file size/SHA-256 verification. The first `check_larger_model_feasibility.py` attempt failed its memory threshold; its evidence is retained. A separate v0.2 protocol and `check_larger_model_no_repack.py` use the runtime's `--no-repack` option. That feasibility attempt passed. `run_larger_model_pilot.py` retains this flag and records the independent `qwen4b_json_development_v0_2` pass; it refuses overwrite and has a memory-stop policy. `compare_larger_model.py` verifies sources/reference identity, recomputes paired scores and generates Part 10, failed-case evidence and the comparison graph. The larger-model weights remain local and ignored by Git. These scripts are not a switch to the larger model in any live system.

## Targeted validator probes

`00_admin/build_validator_probes.py` authors a fixed set of 20 white-box development cases and 29 hand-authored candidate responses; six cases have no forced reference label because of contract boundaries. `run_validator_probes.py` replays the unchanged validator and preserves source snapshots, refusing overwrite. `report_validator_probes.py` verifies recorded hashes and regenerates Part 11 and its graph from saved replay counts. This is not a model experiment or unseen evaluation. The original implementation and prior experiment evidence remain unchanged.

## Versioned full-consumption development baseline

`metadata_recognizer_v2.py` and `metadata_validation_v2.py` implement the declared bounded v2.0 subset. A separately specified double-negation correction is in the `_v2_1.py` versions. The corresponding `evaluate_metadata_v2*.py` scripts refuse overwrite and replay 101 saved/authored candidates across four baselines without new model inference; both runs and source snapshots are retained. `test_metadata_v2_1.py` contains the expanded eleven-check suite. `report_metadata_v2.py` verifies both source snapshots and generates Part 13, its compact audit and the trade-off graph. Probe fixes come with a large original-data coverage loss, explicitly reported; this is not a general correctness or novel-method claim.

## Compositional coverage extension

`metadata_recognizer_v2_2.py` extends the frozen v2.1 primitives with clause ordering, a declared record heading and checked omission/equivalence annotations. The v2.2 specification precedes the new versioned 101-candidate replay. `test_metadata_v2_2.py` has nineteen development checks. `evaluate_metadata_v2_2.py` snapshots its parent dependency as well as current modules and refuses overwrite. `report_metadata_v2_2.py` verifies sources and creates the version comparison, remaining-gap CSV, Part 14 and graph without new inference. Original coverage improves to 21/36 while fifteen inputs remain unsupported; results are explicitly development-only.

## Explicit field-binding extension

`metadata_recognizer_v2_3.py` adds checked quantity/site-to-field bindings to the frozen v2.2 grammar. The specification precedes implementation and a separate 101-candidate replay. `test_metadata_v2_3.py` contains 26 development checks. The evaluator preserves both parent modules and refuses overwrite; the report script compares v2.2/v2.3 hashes, coverage, interpretation changes and remaining gaps. All model outputs remain the original saved responses. Original input coverage is 24/36; the remaining twelve are recorded explicitly. No unseen-evaluation or new model-performance claim follows.

## Relational single-site constraints

`metadata_recognizer_v2_4.py` adds declared simultaneous site requirements and bound precedence annotations, using the frozen earlier primitives. The current suite has 34 checks. The versioned evaluator replays the same 101 candidates without new inference and snapshots all parent modules; the report verifies sources, saves the previously unresolved known-failure trace and exposes nine remaining original input gaps. Coverage reaches 27/36; the raw model scores remain unchanged. Development repairs do not establish unseen robustness or novelty.

## Frozen construction stress test

The protocol and `00_admin/build_frozen_stress.py` define a finite synthetic set before execution, with construction-defined meanings and authored mutations. `run_frozen_stress.py` verifies the v2.4 source freeze, cross-checks Decimal/Fraction arithmetic, and refuses overwrite. Results retain one trace per instruction and compact decisions for 1,800 candidates across four controls. `report_frozen_stress.py` recomputes metrics and checks hashes before generating Part 17 and its figure. The 510 strings are not independently authored natural-language evaluation; no new inference, latency claim or general correctness guarantee follows.

## Overall evidence limitations

I have no held-out dataset, independently reviewed reference annotations, aircraft performance results, or evidence that these fixtures represent real operator language. Scores on these constructed examples cannot establish general superiority of parsers or language models, aircraft readiness, or a novel research contribution.
