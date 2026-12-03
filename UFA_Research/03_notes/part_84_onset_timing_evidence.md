# What the onset timing evidence supports

3 December 2026. Task 6 is complete as an evidence investigation. A published timing statement supplies a directional annotation-delay hypothesis, but the available observations do not establish an empirical physical-onset uncertainty range for our processed score rows. I retain the current bounds as hypothetical sensitivity calculations and do not claim calibrated timing coverage.

## Primary documentation

The complete six-page [ALFA arXiv v2 paper](https://arxiv.org/abs/1907.06268v2) was read, extending the earlier selected-section review. Complete PDF pages 2, 4 and 5 were rendered and visually inspected. Section 2.2 describes a periodic fault-status publisher; Section 3.3 describes approximately 5 Hz status messages and states a possible first-message delay of up to 0.2 seconds. Section 4 distinguishes online detection-time measures from offline evaluation.

The documented delay points from a fault toward a later first status message. It does not specify a symmetric timing-error distribution or a confidence level. Nor does it establish the relation between recorded status and the onset of a particular sensor-visible physical response. The [creator page](https://theairlab.org/alfa-dataset/) provides dataset and tool provenance. Paper and creator descriptions are not per-event timing measurements in the evaluated CSVs.

## Released timestamp observations

I inspected all 37 previously acquired failure-status CSVs across 36 annotated folders. Every source payload was rechecked against its saved byte length, CRC and SHA. A separate checker read the original processed ZIP, verified its complete SHA and independently parsed timestamps using decimal arithmetic. The archive remains bound to the registry-verified MD5 recorded during the earlier acquisition.

Using the nanosecond interpretation employed by the reviewed preprocessing gives:

| Observation | Result |
| --- | --- |
| Annotation rows | 2,203 |
| Consecutive post-onset message gaps | 2,166 |
| Minimum gap | 0.174444928 s |
| Pooled median gap | 0.492524432 s |
| Maximum gap | 0.535141472 s |
| Gaps above 0.2 s | 1,693 |
| Files containing a gap above 0.2 s | 37 of 37 |

The files contain only positive status values. The first message in each annotated folder matches the earlier annotation gate. All per-file statistics and every integer gap are preserved, including the differing spacing patterns. The pooled median is not the sampling rate of every file, and a gap barely over 0.2 seconds can reflect jitter. I do not infer a common replacement rate or a cause from these results.

The nominal-rate description and released later-message spacings require a version, clock and recording-path explanation before a hard first-delay bound can be justified solely from sampling cadence. These observations do not prove that the paper's first-delay statement is false: the unknown first phase could differ from the later gaps. They also do not measure an actuator's physical response time.

## Why the first onset cannot be recovered from these gaps

Later positive messages do not show the time when the fault was activated or the last confirmed healthy status. Without a separately justified initial-delay restriction, different earlier onset times can generate the same observed positive-message sequence. A histogram, sample median or largest later gap cannot identify that unseen initial delay. In particular, I do not replace 0.2 seconds with 0.4925 or 0.5352 seconds.

If the paper's delay statement applies to the same onset target and clock, a first-message timestamp a implies a conditional onset interval [a-0.2 s,a]. This is a source-motivated one-sided hypothesis. Our existing symmetric band is a wider envelope of that interval only after the clock and onset mapping assumptions are accepted; symmetry is not documented by the source.

The [protocol](../00_admin/onset_timing_evidence_protocol_v0_1.md) records how a conditional one-sided replay could be performed without changing scores. That optional replay was not executed: the clock transfer and event-specific latency premise remain unresolved. Running a narrower contract would not itself validate that premise. Existing hypothetical outputs remain unchanged.

For a future real alarm time b, the same conditional assumption would give true delay b-onset in [b-a,b-a+0.2 s]. This illustrates why message-relative delay and physical delay differ. The current retrospective feature pipeline and ranking scores do not supply a causal alarm stream, so no detection-delay result is calculated.

## Preprocessing and measurement requirements

The inspected P41 preprocessing reads the first `%time` in each status CSV, takes the earliest across surfaces, and labels grid points from that timestamp onward. It averages features onto a 100 ms grid and applies forward/backward filling. The project boundary mask then excludes rows within 200 ms of that first timestamp. These are reproducible transformations; none measures fault-to-message latency. A finer grid cannot create missing onset evidence, and backward filling prevents an automatic online interpretation.

A defensible timing calibration would need the onset target defined first: activation state, actuator response and sensor-visible deviation are different targets. It would then need event-specific reference timestamps on a mapped common clock, the relevant recording/publisher versions, any transport or logging delays, and a justified way of transporting a measured timing rule to separate evaluation events. The present files and read code do not provide that complete chain. Mobile-health timestamp noise from P56 cannot substitute for it.

No message was sent to the creators. The concrete unresolved questions are which clock `%time` represents in this release, how it relates to the fault-activation timestamp, whether the stated bound covers the recording path, and how the different observed status spacings arose. These remain evidence gaps, not guessed answers.

## Research decision

The onset model has a documented directional motivation but no independently established physical coverage on these evaluation rows. The physical-calibration gate remains unmet. I close promotion of this branch as a physically validated novel method and retain it as a reproducible conditional sensitivity report. Further work can qualify a separate dataset or acquire genuine timing evidence under a new design; it must not present the current timing assumption as resolved or automatically proceed to a predictive experiment.

Evidence: [descriptive audit](../04_data/onset_timing_evidence_v0_1/result.json), [all file statistics](../04_data/onset_timing_evidence_v0_1/files.json), [all derived gaps](../04_data/onset_timing_evidence_v0_1/gap_records.json), [ZIP-backed checks](../07_logs/part_84_timing_checks.json), [source-spacing figure](../05_figures/onset_timing_evidence_v0_1/annotation_spacing.png), and the [earlier scope](part_51_annotation_gate_and_fixed_baseline_design.md). The source PDF, text and renders remain locally stored and ignored; their hashes and exact review pages are in the audit. No new flight, physical test, detector training or physical-onset reference acquisition occurred.
