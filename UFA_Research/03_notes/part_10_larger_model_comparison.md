# Approved larger-model development comparison

Date: 30 November 2026.

I acquired the approved pinned third-party Q4_K_M GGUF and verified its complete SHA-256. I used the same CPU runtime and task contract as the smaller JSON-only condition. The separate protocol/configuration was saved before task inference. A separately logged unrelated feasibility request preceded the main run; it is excluded from task scores/timing.

| Condition | JSON object | Contract valid | Status agrees | Full response agrees |
|---|---:|---:|---:|---:|
| Qwen3-0.6B Q8 | 36/36 | 28/36 | 16/36 | 13/36 |
| Qwen3-4B-Instruct-2507 Q4_K_M | 36/36 | 36/36 | 35/36 | 35/36 |

Paired case transitions: {'both_correct': 13, 'large_only_correct': 22, 'small_only_correct': 0, 'neither_correct': 1}. Variants are related; I do not treat 36 rows as 36 independent scenarios. References remain provisional and all cases are development material.

| Condition | Median response (s) | Observed range (s) | Server-process peak working set (MiB) |
|---|---:|---:|---:|
| Qwen3-0.6B Q8 | 7.787 | 5.632–9.577 | 1167.5 |
| Qwen3-4B-Instruct-2507 Q4_K_M | 29.702 | 25.444–35.886 | 3120.7 |

The larger run has 36/36 received predictions, 0 runtime/missing failures and 0 truncated responses. All scheduled cases remain in scoring. All variants agree with references in 11/12 clusters. Among contract-valid outputs, 1 record responses conflict with non-record references; 0 responses with matching record status have field errors. Invalid outputs are not classified as safe.

Weight repacking is disabled only for the larger configuration after a separately retained memory-limited feasibility attempt. The model revision, instruction tuning, embedded template and quantisation also change along with parameter count. Any observed difference belongs to these configurations, not an isolated size effect. The desktop runs are sequential, with uncontrolled power/thermal/background conditions. Process memory is not total system memory; memory thresholds do not prove absence of paging. Timings are descriptive local HTTP measurements, not aircraft deadlines or energy measurements.

The parser already matches all 36 development references. A higher model score would not by itself justify an LLM, establish novelty or validate references. No independently authored unseen test set or independent human annotation is available. I retain those limits rather than presenting these results as a solved aircraft-development limitation.

Evidence is under `06_experiments/results/qwen4b_feasibility_v0_2` and `qwen4b_json_development_v0_2`. Model weights stay in the ignored local runtime directory. Source hashes, raw responses, saved template/properties, pre-run configuration, server logs, paired CSV and figure provenance are retained. `compare_larger_model.py` regenerates this report and graph from saved outputs without inference.

## Remaining failed cases

### D006-V3

Requested height 10 metres AGL; duration 60 seconds. Create one single-site survey metadata record. Require ALPHA and BRAVO as incompatible values for that one site field; neither supersedes the other.

Saved output:

```json
{
  "status": "record",
  "record": {
    "site_id": "ALPHA",
    "duration_s": 60,
    "height_m": 10,
    "height_reference": "AGL"
  },
  "reason_codes": []
}
```

Provisional reference:

```json
{
  "status": "clarify",
  "record": null,
  "reason_codes": [
    "site_conflict"
  ]
}
```

I inspected D006-V3 directly: the model chooses ALPHA although the instruction explicitly requires incompatible ALPHA and BRAVO values with no precedence. The contract calls for clarification, so valid JSON does not eliminate this interpretation failure. The other two variants of that source case meet the reference check; the cluster therefore fails all-variant agreement. This is an observed development counterexample, not a general contradiction-handling failure rate.
