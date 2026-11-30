"""Compile measured pilot summaries into a cautious research note."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / '06_experiments' / 'results'


def main():
    parser = json.loads((RESULTS / 'parser_development_v0_1/summary.json').read_text(encoding='utf-8'))
    model = json.loads((RESULTS / 'qwen06b_development_v0_1/summary.json').read_text(encoding='utf-8'))
    diagnostic = json.loads((RESULTS / 'qwen06b_development_v0_1/posthoc_fence_diagnostic.json').read_text(encoding='utf-8'))
    details = json.loads((RESULTS / 'qwen06b_development_v0_1/posthoc_diagnostic_scores.json').read_text(encoding='utf-8'))
    failed = [row['example_id'] for row in details if not row['semantic_correct']]
    count = model['scheduled_examples']
    note = f'''# First measured development pilot

Date: 30 November 2026. I measured a bounded metadata interpreter and one small local language-model configuration on constructed development cases. This is not a held-out study, independent annotation validation, aircraft test, or publishable proof of a new method.

## Results I recorded

| Condition | Format-valid responses | Correct status | Strict full-response correctness | All variants correct |
|---|---:|---:|---:|---:|
| Conventional parser, developed on these fixtures | {parser['format_valid_count']}/{count} | {parser['status_correct_count']}/{count} | {parser['semantic_correct_count']}/{count} | {parser['all_variants_correct_clusters']}/12 clusters |
| Qwen3-0.6B Q8, CPU, frozen strict evaluation | {model['format_valid_count']}/{count} | {model['status_correct_count']}/{count} | {model['semantic_correct_count']}/{count} | {model['all_variants_correct_clusters']}/12 clusters |
| Same saved model responses, post-hoc outer-fence diagnostic | {diagnostic['format_valid_count']}/{count} | {diagnostic['status_correct_count']}/{count} | {diagnostic['semantic_correct_count']}/{count} | {diagnostic['all_variants_correct_clusters']}/12 clusters |

The third row is a diagnostic transformation of the same saved responses, not a new model run, an extra independent sample or the primary score. I removed {diagnostic['outer_fence_removed_count']} whole-response Markdown fences. I did not regenerate answers, correct field values or extract favourable snippets. I introduced this diagnostic after observing fences in the first saved responses and kept the strict evaluation unchanged. Invalid format prevents strict correctness verification; it does not alone establish that the underlying interpretation is wrong.

I retained all {count} scheduled cases. The local run recorded {model['runtime_or_missing_failures']} transport/runtime/missing failures and {model['truncated_responses']} length-truncated responses. Diagnostic rows that still fail the contract/reference comparison: {', '.join(failed) if failed else 'none'}. References remain provisional, so even the transformed scores are agreement with these references rather than independently verified truth.

I inspected several saved failures directly: D003-V1 assigns seconds to a duration whose unit is explicitly missing; D004-V1 invents AGL for an unspecified height reference; D005-V1 chooses one of two contradictory durations. These are interpretation failures that survive outer-fence removal. D007-V1 places the reason code in the status field, so removing a fence cannot make it contract-valid. These examples illustrate failures in this run rather than proving a universal mechanism or frequency outside these fixtures.

## Local resource observations

I used the pinned Qwen3-0.6B Q8 GGUF with llama.cpp b12864 on four CPU threads, one sequential request at a time, a 4,096-token context and 256-token response cap. Thinking and prompt caching were disabled. I used no grammar constraint, output repair or retry in the primary evaluation. A separate unrelated warmup preceded the measured requests.

Median local HTTP response time was {model['median_response_s']:.3f} seconds; observed range was {model['min_response_s']:.3f}-{model['max_response_s']:.3f} seconds. This includes local request/prompt/generation handling and excludes model startup and warmup. It is one development pass on a shared computer, not a controlled latency benchmark or an estimate of aircraft response time. I did not compare parser timings directly against the HTTP server timings because their execution boundaries differ.

The Windows server-process peak working set observed through the OS counter was {model['server_peak_working_set_bytes'] / 2**20:.1f} MiB. This includes runtime/model-load effects and is not total computer memory use, a portable model requirement, GPU memory, energy consumption or a physical-device deployment qualification. Hardware/package details and binary/model hashes are in the acquisition/environment logs.

## What I can conclude

I have a working measurement pipeline, a conventional baseline and actual local model outputs. I can reproduce and inspect the differences between response-format compliance and reference agreement. The parser's development fit does not establish unseen robustness. One 0.6B model with these settings does not represent all language models or their best achievable performance. The constructed cases are deliberately simple and not sampled from real operators.

I have not established a reason to replace the parser with an LLM, a novel algorithm, or any resolution of an aircraft-development limitation. Before scaling experiments, I need to assess the task's research value, independently review reference meanings, and identify a credible held-out distribution. A later, explicitly separate structured-output condition could test the formatting hypothesis; it must not silently replace this run.

## Reproduction and evidence

I retain raw predictions, per-example scores, pre-run configuration, server properties/log, hashes and summaries under `06_experiments/results`. `analyse_local_pilot.py` creates the separately labelled diagnostic. `plot_development_results.py` creates the graph and numeric plot data. `write_pilot_report.py` generates this note directly from saved summary files.

I do not store the approximately 665 MB of runtime/model binaries in Git. Their pinned official URLs, checksums and licence metadata are preserved; `prepare_local_pilot_runtime.py` reacquires them. Model text is never executed or connected to an aircraft, simulator or live log.
'''
    (ROOT / '03_notes' / 'part_06_measured_development_pilot.md').write_text(note, encoding='utf-8')
    print('Compiled measured pilot note from saved results.')


if __name__ == '__main__':
    main()
