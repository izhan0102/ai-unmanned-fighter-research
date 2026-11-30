# Explicit value-to-field binding coverage

Date: 30 November 2026.

I preserved the v2.2 result before specifying and implementing this extension. v2.3 recognises an explicit `For ... record, use ...` binding list. It requires the stated output role to match a quantity’s unit dimension and consumes the complete list. It does not look up case IDs, infer units from model outputs or delete trailing clauses.

The latest suite contains 26 developer-authored regression checks: the prior 19 plus seven for binding order/values, mixed forms, dimension mismatch, site/numeric mismatch, trailing commands, repeated quantities and raw-span/role integrity. All pass. These checks are development material, not independently authored evaluation.

| Development measurement | v2.2 | v2.3 |
|---|---:|---:|
| Original instructions recognised | 21/36 | 24/36 |
| Correct 0.6B outputs withheld | 2 | 0 |
| Correct 4B outputs withheld | 14 | 11 |

The newly recognised original instructions are D001-V3, D010-V3, D012-V3. In this replay, no previously recognised row is lost and no shared interpretation changes. The added rules also handle changed values, sites and order in the regression suite; that is not evidence of independent generalisation.

All 14 labelled probe instructions remain covered, all 13 correct authored candidates are retained, all ten incorrect authored candidates are flagged, and all six unlabelled boundary candidates remain unresolved. For the original saved model outputs, the checker releases 13 correct smaller-model responses and 24 correct larger-model responses, with no observed wrong releases. Complete release/error/withholding denominators for all four baselines remain in the replay summary.

These are the same 101 saved/authored candidates used in earlier development replays. There is no new model inference, new model accuracy, latency measurement, statistical inference or independent annotation. The 0.6B and 4B models still have their original 13/36 and 35/36 provisional-reference scores; filtering does not change those raw results.

## What remains unresolved

There are still 12 unsupported original instructions, including 11 correct 4B responses. The remaining wrong 4B output D006-V3 is also outside coverage. The checker has not yet demonstrated understanding of that relational site conflict. Remaining inputs and exact reasons are retained in `remaining_coverage_gaps.csv`.

Named-site headings, complex simultaneous constraints, single-site relational clauses, background/context preambles, active export requests and a duration introduced by `for` remain among the gaps. They require separately specified scope handling, not a keyword shortcut. The current supported meaning is already available from the recognizer alone, so these results still do not establish an added LLM benefit there.

The contribution remains an exploratory, reproducible development investigation. Detailed methods/artifact review and a defensible evaluation beyond these repeatedly inspected fixtures are necessary before a novel-method claim. No aircraft capability follows from this metadata study.

Evidence: v2.3 specification and implementation; versioned replay with all parent-module snapshots under `06_experiments/results/metadata_v2_3_development_v0_1`; figure under `05_figures/metadata_v2_3_development_v0_1`. `report_metadata_v2_3.py` verifies frozen source hashes and regenerates the report/graph from saved results.
