# Part 41 — A measurable aircraft-data question, before another model

Date: 2 December 2026. Status: source and feasibility screen, not a selected contribution or completed experiment.

I am considering this question: **How reliable is an offline fault-review result when evaluated on genuinely separate source recordings rather than overlapping extracts?** The outcome would concern retrospective review of public, unarmed UAV recordings. It would not demonstrate fighter capability, flight control, recovery, targeting or an aircraft simulator.

## Why consider ALFA?

The [ALFA authors' abstract](https://arxiv.org/abs/1907.06268v2) describes recorded fixed-wing UAV data with fault-time and fault-type labels. Those labels could provide an observable reference for retrospective evaluation, unlike a dataset without verified fault outcomes. This is a reason to inspect feasibility, not evidence that a new detector is needed.

I archived the [creator page](https://theairlab.org/alfa-dataset/), [repository metadata](https://api.figshare.com/v2/articles/12707963), dataset README and tools README. The record lists a 271,996,798-byte processed archive, including multiple representations according to the documentation. I have not downloaded that archive, inspected its numerical samples, verified its archive checksum or measured memory use. Its listed file size alone does not establish laptop feasibility.

The documentation's 47 processed sequences must not be treated as 47 independent physical flights. The creator table includes suffixed sequence identifiers and normal-labelled entries. I still need an explicit mapping from extracts to source recordings and label definitions. Missing mapping would constrain or stop a generalisation claim; a guessed filename grouping would repeat the Part 36 mistake.

The registry reports CC BY 4.0; its bundled README says CC0. I preserve both statements without resolving the discrepancy. For now I retain attribution and do not redistribute the numerical dataset. The tools README has a separate BSD licence. No tools were installed or run.

## Closest work already overlaps

| Source and reading depth | Existing overlap | Consequence |
| --- | --- | --- |
| ALFA, arXiv:1907.06268v2; abstract and dataset documentation | Labelled real fixed-wing fault recordings and evaluation resources | The dataset and general detection task are existing work. |
| [TGTV, arXiv:2610.38106v2](https://arxiv.org/abs/2610.38106v2); abstract and version metadata | Telemetry anomaly analysis, evidence-constrained LLM diagnosis and cross-flight holdout | Adding an LLM or using flight holdouts alone cannot be my novelty claim. |
| [AeroTSBoost, arXiv:2605.25639v2](https://arxiv.org/abs/2605.25639v2); abstract and version metadata | Temporal-statistical features, lightweight boosted classification and ALFA leave-sequence-out evaluation | A cheap classifier or sequence holdout alone is also insufficient. |

These are author-reported approaches, not independently reproduced results. The current TGTV v2 title and author list differ from its earlier indexed v1; I record the reviewed v2 explicitly. I have not read the full methods, checked their implementation or established a gap in either paper. This screen is not an exhaustive literature review.

## Gates before fitting anything

1. Read the ALFA data-definition/evaluation material and the closest papers' full evaluation methods. Record what their splits actually exclude and how they handle source identity, labels and preprocessing.
2. Inspect a bounded processed-directory listing and one documentation-backed sample. Resolve label semantics, time units, missingness, feature availability and the extract-to-recording relationship. Preserve source bytes and checksums.
3. Decide whether a meaningful unresolved evaluation question remains. If existing work already answers it, either reproduce a clearly identified result or stop this candidate; do not rename existing work as a discovery.
4. Only after those gates, freeze one offline protocol: source-grouped partitions; an untouched evaluation set; training-only preprocessing; label fields excluded from predictors; simple comparisons; recording-level uncertainty and failure criteria. Numerical thresholds and partition sizes remain unset until feasibility is known, before evaluation outcomes are inspected.
5. Run a small feasibility case before any full study. Report false alarms, missed recorded events, exclusions, runtime and memory with their denominators. Do not count overlapping windows as independent flights or choose thresholds on evaluation labels.

The later paper could include a reproducible method comparison, a defensible negative result, or a narrowly supported methodological finding. It cannot yet promise a new discovery. The clock audit remains an appendix candidate supporting data interpretation; further clock features and model sweeps are paused. Qwen weights are unchanged, and no ALFA detector has been trained.

## Archived evidence

- `01_sources/artifact_metadata/part_41_primary_screen.json`: versioned bibliographic facts and reading depth.
- `07_logs/part_41_source_acquisition.json`: original documentation acquisition hashes.
- `04_data/part_41_candidate_gates.csv`: current pass/pending/stop conditions.
- `03_notes/part_40_export_review_and_scope_decision.md`: supporting clock-study decision.
