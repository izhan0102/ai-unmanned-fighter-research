# Part 49 — Replaying the annotation branch on actual source inputs

Date: 2 December 2026. Completed local preprocessing replay; no detector training or scoring.

## From a conditional observation to a measured result

Part 48 identified a static question: would the sequence explicitly named `no_ground_truth` build into usable data and receive zero labels? I now tested that question with the original public CSV input and unchanged reviewed functions from the [P41 author code artifact](https://doi.org/10.5281/zenodo.22995000).

Before acquisition, I froze the unknown folder and a normal-named control chosen by minimum summed compressed CSV-member size among the ten eligible normal-named folders. The control is `carbonZ_2018-10-18-11-08-24_no_failure`. It is a size-selected control, not a representative or independently certified healthy flight.

I acquired every CSV in both folders: 66 complete members, using 4,222,734 requested range-body bytes. Each size, CRC and SHA-256 was checked and independently rechecked. Original CSV values remain local and ignored; the research archive retains hashes and derived time/label records.

## A deliberately limited, pinned-data-dependency replay

Before calls, I found that the default environment differed from the artifact's pinned NumPy/pandas requirements. I used the existing Python 3.13 interpreter and installed NumPy 2.2.6 and pandas 2.3.3 in an isolated local dependency directory. The install report records transitive packages and hashes. This matches the two pinned data-processing packages, not every component of the original paper's machine or training environment.

I extracted literal mapping constants and only the reviewed `read_topic`, `failure_onsets` and `build_flight` function ASTs. Those functions were executed on isolated local copies at 10 Hz. The full downloaded module, its command-line entry point, model stack and parquet output were not executed. This is a new execution phase; earlier reports accurately described their then-static review. Function source hashes, driver hash, parameters and environment were saved before calls. CSV feature values were processed in memory as required by those functions, but no physical feature values were analysed as aircraft behaviour or saved in derived output.

## First replay results

| Input | Returned rows | Zero-labelled rows | Sample-grid mass N/10 (s) | Last-minus-first grid timestamp (s) |
| --- | ---: | ---: | ---: | ---: |
| Explicitly unannotated | 2,054 | 2,054 | 205.4 | 205.3 |
| Normal-named control | 264 | 264 | 26.4 | 26.3 |

Both functions returned usable frames without warnings. Onset metadata is missing in both; their folders contain no failure-status CSV. The unknown input therefore does reach the zero-label branch in this local replay. That does not establish the sequence's true condition, justify interpreting it as healthy, or prove the author's exact historical inputs or metrics.

My alternate policy excludes the explicit unknown's 2,054 rows from labelled evaluation and leaves its original returned labels unchanged in the archived artifact-output view. The normal-named control is retained only as a source-category control; its health was not independently validated.

Grid mass and timestamp span differ by one 0.1-second sampling interval. Neither quantity is the full study's false-alarm exposure: model-window alignment, calibration exclusions, eligible score times and predictions are not replayed here. No AUC, F1 or alarm-rate effect is measured.

## Independent checks

The standard-library checker did not execute author functions or use pandas for its reconstruction. It parsed original headers and canonical integer `%time` values for the 13 mapped topics in each input, derived ceil/floor 100,000,000-ns grids, and rechecked every saved label and time index. Relative floating-point times were checked to 1e-9 seconds; grid endpoints and counts use exact integers. All 66 source CRC/SHA checks passed.

Protocol: `00_admin/alfa_annotation_replay_protocol_v0_1.md`. Environment decision: `00_admin/alfa_annotation_replay_environment_note.md`. Selection and acquisition: `04_data/alfa_annotation_replay_v0_1/`. Executed-function configuration and results: `06_experiments/results/alfa_annotation_replay_v0_1/`. Independent time bounds and checks: `04_data/annotation_replay_independent_v0_1/` and `07_logs/part_49_replay_checks.json`.

This resolves the local usability question and quantifies the ambiguous data's contribution in one input. It is not yet a novel method or a published-score error. The full-population follow-up is separate and explicitly informed by these outcomes.
