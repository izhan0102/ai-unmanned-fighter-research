# First local development measurements

Date: 30 November 2026.

I implemented a bounded conventional metadata interpreter, a shared strict scorer, prediction runners and scoring tests. The parser takes instruction text only and does not open references. I developed its rules with knowledge of the development task/cases and do not treat its 36/36 agreement as held-out accuracy.

No local model runtime was initially available on PATH. I acquired the pinned official llama.cpp b12864 Windows CPU archive and official Qwen3-0.6B Q8 GGUF revision recorded in part_06_runtime_acquisition.json. Both matched published hashes. I kept binaries/weights under .local_runtime outside the research archive and Git; no cloud inference or paid service was used. Optional plotting dependencies were installed only into the local workspace dependency directory.

I saved the model configuration before execution, ran an unrelated warmup, then made 36 sequential local requests. I did not modify the prompt, settings or primary scorer during the pass. The runner opened reference answers only after response generation. No retries, grammar constraint or output repair were used. Raw responses, errors, finish reasons, request timings, server process-memory counters, server properties and server logs were retained. The local server was stopped after the run.

After observing outer Markdown fences in the first saved responses, I added a separate post-hoc diagnostic that strips only one whole-response fence. I retained primary results unchanged. I manually inspected saved examples showing invented duration units/height references, resolution of explicit contradictions and an invalid status. These are observed errors in this run, not a general failure-rate estimate.

Nine parser/scoring tests passed before the model analysis; two additional post-hoc-diagnostic tests subsequently passed, making eleven new tests. The prior six fixture-integrity tests are separate. I generated a graph from saved measured counts/timings and visually reviewed it. Plot inputs, source hashes and package versions are preserved.

I generated Part 6's result note from saved summaries. I have not created held-out data, obtained independent annotation, performed a power/thermal study, evaluated any aircraft, or established novelty. The 36 fixtures remain development material. A separate structured-output condition would be a new experiment, not a correction to this one.
