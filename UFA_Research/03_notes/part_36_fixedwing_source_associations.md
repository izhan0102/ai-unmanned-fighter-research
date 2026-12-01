> **Superseded on 2 December 2026:** a numeric-ID key conflated nested and root folders. The mixed-source lap-32 claim, 115/1/4 counts and source graph below are retracted. See [Part 37 correction](part_37_fullpath_correction_and_clock_audit.md). Original report bytes and outputs are preserved.

# Part 36 — Source associations in the fixed-wing release

Date: 1 December 2026. This is an exploratory source-provenance audit, not a prediction experiment, new algorithm or aircraft-development result.

## Concrete result

The already archived Pixhawk directory contains source-recording prefixes inside the ungrouped lap filenames. I analysed every such path, not just a few selected examples. All 120 lap IDs have a same-numbered grouped CSV and an ungrouped folder. This numerical naming correspondence and the README's layout description support a filename-level association; identical numerical contents across layouts have not been verified.

| Filename-level status | Lap folders |
|---|---:|
| One named source and a matching raw `.ulg` path | 115 |
| More than one named source | 1 |
| One named source without a matching raw path in this archive | 4 |
| Total | 120 |

There are 14 distinct source-name prefixes, 13 raw ULog paths and 121 lap-to-source associations. The association count exceeds 120 because lap 32 names two sources. Raw filenames are not independently verified UTC flight timestamps or proof of the number of physical sorties.

## Exceptions preserved

Lap 32 contains 141 topic filenames beginning with `log_84_2025-8-22-10-27-06` and another 141 beginning with `log_86_2025-8-22-12-18-38`. Both named recordings have raw paths. I did not choose one set, discard the other, or label the folder corrupt. It could reflect packaging or processing choices that need content/documentation checks. This batch does not resolve which source the grouped lap-32 CSV represents.

Laps 117–120 name `log_1_2025-7-3-08-59-46`; that prefix has no corresponding raw `.ulg` entry in the inspected release. This is absence of a matching path in this archive, not proof that a recording never existed or that the numerical data are false. The README separately flags entries 117–120 as lacking a calibrated Pitot tube. The shared IDs do not establish that the two observations have the same cause, and I did not apply a correction.

The complete lap map, all 121 association edges, source-topic counts and witness paths are saved. Each status explicitly marks physical-flight and content identity as unverified.

## Candidate grouping without forced assignment

As a conservative metadata aid, I connected lap folders that name any common source. The ambiguous folder retains both source links, so it joins the log-84/log-86 folders into a 17-lap block. All 120 folders remain in 13 candidate graph components, with sizes 8, 17, 9, 10, 9, 9, 9, 9, 9, 9, 9, 9 and 4. No named source crosses components.

These are filename-association components, not 13 proven independent flights. Shared collection day, circuit, hardware, processing or an incorrect filename could introduce other dependencies. A source could also contain more than one physical flight. Graph grouping cannot establish those facts. The mapping is therefore not yet an approved train/test split.

For a study claiming generalization to unseen source recordings, an arbitrary lap split could place samples naming the same recording on both sides. That is an evaluation-design concern. It does not by itself prove label leakage, quantify prediction optimism, or make a within-record forecasting task invalid. Those claims require a defined task and numerical comparison; neither was performed here.

## Prefix probe and bounded failures

I saved a protocol selecting grouped files 1, 2, 60, 61, 117 and 120 for a 32-KiB prefix probe, plus a small additional README. The first script had an overescaped filename pattern and also failed to acquire the Pixhawk directory after network timeouts. I preserved it and its outputs. Version 0.2 corrects the pattern, which was checked against the complete archived directory, and allows 35 seconds per request rather than 20. Its results and failed requests remain separately archived; neither version fits a model.

The corrected probe's actual acquisition and header results are tabulated below. A fixed-size prefix may end before even the header newline, so successful byte acquisition is not successful schema extraction. Missing clock semantics must not be repaired by guessing units or assuming a boot-relative timestamp is UTC. No predictor errors, performance target or aircraft controller were evaluated. Source prefixes remain an ignored local cache with paths/hashes; derived evidence and scripts are tracked.

| Version | Archive | Acquisition completed | Selected IDs reached | Complete headers | Error |
|---|---|---|---|---|---|
| v0_1 | Speedybee DataSet.zip | True | [] | [] | None |
| v0_1 | Holybro Pixhawk.zip | False | [] | [] | RuntimeError: ['TimeoutError: The read operation timed out', 'TimeoutError: The read operation timed out', 'TimeoutError: The read operation timed out'] |
| v0_2 | Speedybee DataSet.zip | True | [] | [] | None |
| v0_2 | Holybro Pixhawk.zip | True | [1, 2, 60, 61, 117, 120] | [False, False, False, False, False, False] | None |


All six corrected CSV-prefix requests succeeded, but every 32-KiB prefix contains zero newline bytes. None supplies a complete header or a complete time-data row. The bounded probe is therefore inconclusive about schema, clock units and numerical lineage; the cap was not enlarged to force an answer. The independently checked result is in `07_logs/part_36_probe_checks.json`.

## Verification, scope and next action

A separate checker used string-token parsing and breadth-first graph traversal, rather than the audit's regular expression and union/find grouping. It reproduced all 120 lap rows, 121 edges, source-topic counts, exception IDs and component membership, and verified input/code hashes. This is numerical/metadata verification, not independent physical validation or source-author confirmation. The graph was plotted with saved numeric data and visually inspected.

The additional source README was acquired and read as documentation; it does not add a raw-to-lap crosswalk. New code snapshots and initial failure details remain visible. No new model was trained, source data repaired or publication novelty claimed. The current observation concerns a civil small fixed-wing telemetry release, not a fighter surrogate or an implemented unmanned aircraft.

The next substantive action is to verify content correspondence for the ambiguous and missing-source cases and obtain a defensible time/schema description. Use bounded, targeted content checks with explicit rules rather than expanding an unconstrained search until a preferred result appears. If that succeeds, define a frozen offline evaluation question and compare source-grouped versus segment-level protocols using appropriate baselines. If it fails, disclose the sample-identity limitation and do not present performance as generalization to independent new flights. Closest prior provenance/grouping work must still be reviewed before any originality claim.

Artifacts: `04_data/idfds_filename_provenance_v0_1` (all maps/edges/counts), `04_data/idfds_provenance_probe_v0_1` and `v0_2` (preserved probe outputs), `07_logs/part_36_filename_checks.json`, `07_logs/part_36_probe_outcomes.json`, and `05_figures/idfds_filename_provenance_v0_1`.
