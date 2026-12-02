# Part 55: external evidence suitability screen

2 December 2026. I screened UAV-SEAD using the creator's dataset card and repository metadata, plus the paper abstract. This is not a full-paper review or external validation. I acquired no numeric flight telemetry, parsed no annotation file and fitted no model on this source.

P43 is Aykut Kabaoglu and Sanem Sariel, *UAV-SEAD: State Estimation Anomaly Dataset for UAVs*, arXiv:2602.13900v1, submitted 14 February 2026. The [paper abstract](https://arxiv.org/abs/2602.13900v1) describes real PX4 logs and four state-estimation anomaly categories. The [creator card](https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset/blob/774a336a1d1d06b248927a35c2ea1f6869e9e1a4/README.md) is pinned at revision 774a336a1d1d06b248927a35c2ea1f6869e9e1a4. It declares CC BY 4.0. Original bytes, API metadata, the first root-directory listing page, URLs and SHA-256 hashes are archived under S37. The linked annotation toolbox has not yet been acquired or reviewed.

The card reports 1,396 annotated logs and a larger raw population of 3,196 logs. These counts refer to different populations and must not be merged. Its class table lists normal, four anomaly types and uncategorized entries. I calculated the sum of the six reported class counts: 900 + 47 + 197 + 41 + 78 + 141 = 1,404, eight more than the declared annotated total. Overlapping class membership, differing versions or transcription could explain this; the card alone does not resolve it. I do not infer corrupt data or exclusive classes. The uncategorized category is not automatically healthy or equivalent to ALFA's explicitly unlabelled recording.

| Requirement | Current evidence | Decision before an external experiment |
|---|---|---|
| Accessible source and attribution | Creator record and pinned card acquired; card declares CC BY 4.0 | Retain attribution; check actual file and annotation coverage before acquisition |
| Population definition | Card reports distinct raw/annotated totals; class-count sum needs reconciliation | Establish unique source identifiers and multi-label semantics from actual metadata |
| Label meaning | Creator describes expert annotation; file-level versus interval semantics not established by this screen | Review paper methods and annotation format; preserve unknown separately |
| Source independence | No cross-corpus duplicate/content comparison performed | Inventory identifiers and duplicates before choosing untouched partitions |
| Direct feature compatibility | ALFA has a 52-column MAVROS-derived export; this card describes a heterogeneous PX4 schema | No automatic column substitution or use of existing ALFA weights |
| Task compatibility | State-estimation anomalies and multirotor platforms differ from ALFA actuator-fault recordings | A separate data-policy audit could transfer; the same predictive task is not established |
| Compute/storage | Creator documents were small; full telemetry costs not measured | No claimed laptop feasibility or full-download size without an inventory |
| External performance | None measured | Keep external numeric outcomes uninspected until a justified protocol is frozen |

My decision is **conditional candidate for a separate offline dataset-policy study**, not an interchangeable test set. The card itself states platform limitations. Multirotor telemetry cannot validate fighter physics or hardware. The next useful evidence is full-methods/annotation documentation and metadata reconciliation, followed by a prospective audit protocol if the labels support the same question. More ALFA fitting alone cannot supply that external evidence or establish novelty.
