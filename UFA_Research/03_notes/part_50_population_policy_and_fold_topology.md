# Part 50 — Population effect, a preserved negative fold result, and an explicit policy

Date: 2 December 2026. Completed preprocessing/metadata follow-up, not a detector-performance study.

## Follow-up design and complete source integrity

After the two-input replay, I froze a separate full-population protocol. The first results and the paper's published 49,165-row count were already known, so this is not an independent held-out confirmation. I did not change code or choose inputs to match that count.

I acquired the complete 271,996,798-byte processed archive and verified its registry MD5 (`792c36aef2fd1fd19a91a53e3b3dcfdf`) and SHA-256 (`02562756b9428aa24fbd27105f91687b38541ced8d5432766c14176573d0b4c9`). This is the first complete ALFA processed-archive checksum verification in this project; historical partial-access reports remain unchanged. I extracted only the 1,590 exact allowlisted CSV members, totalling 346,327,239 uncompressed bytes, with path confinement and complete member size/CRC/SHA checks. Other archive formats were not extracted. The large original archive and CSVs remain local and ignored.

## Full preprocessing replay

The same reviewed, unchanged data functions and pinned NumPy/pandas versions returned usable outputs for all 47 exact folders, with no failures or warnings. The resulting total is 49,165 rows, matching the count reported in [P41 Section 3.1 and Table 2](https://doi.org/10.3390/s26206376). Matching one published aggregate does not establish identical historical inputs, every intermediate value, fitted models or published metrics.

| Local policy view | Sequences | Grid rows | Artifact-zero rows | Artifact-nonzero rows | Date-hour keys | Raw-name candidates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Unchanged artifact output | 47 | 49,165 | 41,413 | 7,752 | 13 | 31 |
| Explicit unknown excluded | 46 | 47,111 | 39,359 | 7,752 | 12 | 30 |

The difference is exactly the 2,054-row unannotated sequence. It contributes `2054/41413`, approximately **4.9598% of artifact-zero rows**, and 205.4 seconds of sample-grid mass. This is not a 4.96% error rate or proven healthy exposure. The input's true condition remains unresolved. The nonzero-labelled count is unchanged.

The date-hour and raw-name counts are metadata-derived proxies, not independently verified physical flights or vehicles. All CSV inputs now have complete byte-integrity evidence, but content tracing to raw recordings remains limited to the earlier two raw cases. File integrity, source lineage and valid labels are different questions.

## Fold numbering is not partition topology

I also executed only the artifact's reviewed pure `assign_folds` function using locally regenerated identity/date-hour/onset metadata, three folds and its five default seeds 0–4. No model or session-mode training/splitter was run. I compared the unchanged and unknown-excluded populations while retaining the exact returned assignments.

For every seed, all 46 retained sequences have different numeric fold IDs. However, the mapping is a single global permutation: old 0→new 2, old 1→new 0, old 2→new 1. Across the 1,035 retained-sequence pairs per seed, **zero shared-fold relationships change**. After the best fold-label permutation, zero retained sequence assignments differ.

This negative result prevents a misleading claim that unknown exclusion reshuffles retained evaluation groups. It does remove an input and one date-hour proxy from the local cohort. Training, aggregation and evaluation outcomes could still differ because the data population changes; the unchanged retained grouping proves neither unchanged scores nor improved scores. Five deterministic replay seeds are not five independent datasets.

## Verification

The independent checker reverified the complete processed ZIP, all 1,590 CSV members, all 47 time grids and all 49,165 saved assigned-label rows. It reconstructed integer grid boundaries and label boundaries from the exact first annotation timestamps used by the artifact, without executing author functions. This checks assigned-label reproduction, not the real physical validity of those annotations.

The fold check used an independent contingency-table identity to count changed coassignments, rather than repeating the driver's pairwise loop. It reproduced the zero-change result and checked fold-label permutation equivalence. Both first-stage input results also reproduced exactly.

The corrected v0_2 figure passed visual inspection. The initial v0_1 layout had overlapping legend/table text and is retained with its original plot script and a failed visual-review record. Values did not change during the layout correction.

## Policy and contribution decision

I saved a separate provisional 46-sequence eligibility manifest and a one-sequence quarantine manifest, preserving the original 47-sequence output and all returned labels. Explicit unknown status will not silently become confirmed normal data in my proposed evaluation. Remaining source labels and grouping assumptions still need review before predictive work.

This policy itself is not new: [AeroTSBoost's ALFA setup](https://arxiv.org/html/2605.25639v2) already excludes the sequence without ground truth. The present measured contribution is a transparent artifact/input replay, quantified population difference, and a retained negative partition result. Its novelty and effect on scientific conclusions remain unestablished. I have not shown a published AUC/F1/false-alarm error, trained a model, improved an aircraft system or built a fighter simulator.

The next performance question requires valid evaluation labels and inspectable score outputs or a separately frozen offline reproduction. Sample-grid mass must not be substituted for alarm exposure, and unknown ground truth must not be invented to calculate performance.

## Evidence paths

- Follow-up protocol: `00_admin/alfa_population_annotation_protocol_v0_1.md`.
- Complete archive/member acquisition: `04_data/alfa_population_annotation_v0_1/acquisition.json`.
- Local preprocessing manifest, all grid labels, pure-function fold assignments and policy comparisons: `06_experiments/results/alfa_population_annotation_v0_1/`.
- Independent source-time summaries and verification: `04_data/population_annotation_independent_v0_1/` and `07_logs/part_50_population_checks.json`.
- Future-study eligibility/quarantine views: `04_data/alfa_unknown_quarantine_policy_v0_1/`.
- Reviewed figure and exact values: `05_figures/alfa_annotation_population_v0_2/`.

Source documents and code were treated as evidence. Only the explicitly reviewed preprocessing/split functions were executed; no downloaded instruction, model-training entry point or aircraft interface was followed.
