# JSON-only follow-up development experiment

Date: 30 November 2026. I ran a separately specified follow-up using the same model and 36 fictional metadata instructions. I changed only the measured request option to enforce a JSON object. The original run and its post-hoc diagnostic remain unchanged.

The same cases meet the full-response reference check in the new run and the old fence-removal diagnostic. Thus the JSON-only setting removes the raw syntax obstacle in this pass without improving full-response reference agreement. This is a bounded observation, not a claim that constrained decoding can never improve interpretation.

The protocol and source hashes were saved before inference. This follow-up was motivated by observed failures, not independently preregistered. Reference meanings remain provisional.

| Condition | Contract valid | Status agrees | Full response agrees |
|---|---:|---:|---:|
| Original strict | 0/36 | 0/36 | 0/36 |
| Original, fence removed (post-hoc) | 28/36 | 16/36 | 13/36 |
| New JSON-only request | 28/36 | 16/36 | 13/36 |

In the new run, 36/36 raw responses parse as strict JSON objects; JSON syntax and full task-contract validity are separate checks. I recorded 0 runtime/missing failures and 0 truncated responses. All scheduled cases remain in the denominator.

The new condition has 12 contract-valid record responses where the provisional reference requires non-creation or clarification, and 2 record-field errors among responses with a matching record status. Invalid outputs are unclassified, not safe. All variants agree in 4/12 source clusters.

Paired comparison against the old post-hoc diagnostic: {'both_correct': 13, 'new_only_correct': 0, 'old_posthoc_only_correct': 0, 'neither_correct': 23}. These are repeated responses to the same constructed cases, not independent observations or population estimates.

Median local HTTP response time: 7.787 seconds; observed range 5.632-9.577 seconds. Server-process peak working set: 1167.5 MiB. Runs were not interleaved or thermally controlled; I do not attribute timing differences solely to the JSON constraint.

I do not infer correct interpretation from parseable JSON. I retain per-case raw outputs and paired scores so remaining interpretation failures can be examined. This does not establish a novel algorithm, unseen robustness or an aircraft capability.

My next research gate is independent review of reference meanings and selection of a credible unseen distribution. A second pass by the same research assistant does not count as independent human annotation. I must resolve those limits before presenting these development scores as evaluation evidence.

Evidence: `06_experiments/results/qwen06b_json_development_v0_1`; graph and input hashes: `05_figures/json_condition_v0_1`. Reproduce the summaries and graph with `compare_json_condition.py`; use a fresh run directory for any new inference pass.
