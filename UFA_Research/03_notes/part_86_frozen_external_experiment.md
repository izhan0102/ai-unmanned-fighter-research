# Task 8: freeze the external experiment before outcomes

3 December 2026. I froze one bounded external recording-level experiment. The [protocol](../00_admin/external_recording_experiment_protocol_v1_0.md), [configuration hashes](../04_data/external_recording_design_v1_0/config_before_cohort.json), complete candidate ledger, selection ledger, selected cohort and prospective memberships are saved. This is an extension designed after inspecting ALFA results and UAV-SEAD metadata/schema. It is not an original outcome-blind hypothesis, registered preregistration or untouched external validation.

## Concrete cohort

The fixed metadata rules select **113 distinct content identities**: 44 Normal, 24 named anomaly and 45 entirely unannotated. Selection uses 402,457,385 bytes (about 383.81 MiB), below the combined 384 MiB ceiling. Labelled bytes are 268,244,490; unannotated bytes are 134,212,895. The byte ceiling, rather than the recording quota, constrains this particular selection. Selected identities span 78 connected calendar-date components.

| Held-out fold | Normal test | Named-anomaly test | Labelled training | Unannotated training |
| --- | ---: | ---: | ---: | ---: |
| 0 | 15 | 8 | 45 | 33 |
| 1 | 15 | 8 | 45 | 26 |
| 2 | 14 | 8 | 46 | 31 |

These are **metadata-admitted counts**, not a claim that all 113 raw objects have passed content checks. No selected experiment payloads have been acquired. The pilot's five identities occur in no arm. SHA256 identity grouping precedes label assignment and splits. Shared calendar dates stay in the same fold, including dates linked through aliases. This is conservative dependence handling; actual flight or vehicle independence remains unknown.

Uncategorized is never treated as Normal. Duplicate contents become one candidate, annotations are combined across aliases, and unknown-only contents have no evaluation truth. An annotated identity with an unannotated alias cannot also enter the unknown pool. The complete exclusion ledger preserves missing hash, empty, size, date, annotation and pilot exclusions; exclusions are not all mutually meaningful biological failure categories.

## What the experiment will test

The question is whether adding unannotated training recordings as assumed negatives changes held-out ranking beyond a control matching added negative training mass. It is a test of a common labelling decision under a fixed model, not a claim to discover healthy labels.

Exactly eight predictors are fixed: median, IQR, MAD and 95th-percentile absolute deviation for each of gyro magnitude and acceleration magnitude. They summarize each whole recording. Position anomalies may be poorly represented by these predictors; a weak outcome is retained rather than prompting a feature search. Source-level labels can also describe only a small part of a recording.

Three ridge arms are frozen per fold: Q uses labelled training only; U adds the permitted unannotated training records as zero; W uses labelled training only with normal weights increased to match U's negative mass. Labelled-training-only preprocessing is shared across arms. Lambda is one, intercept unpenalized, and no tuning is planned. That gives **nine planned real fits**. None has been executed for this external cohort.

The primary endpoint is the equally weighted three-fold mean of AP(U)-AP(W). Every fold and all predeclared recording-group deletion views must be reported. An average gain cannot establish consistent benefit if a fold reverses, a required deletion reverses, or a required deletion becomes undefined. AUC, Q comparisons, prevalence references and saved scores provide context; pooled fold scores are secondary descriptive output. No deployment precision, physical delay, population confidence interval or practical gain threshold is inferred.

## Checks and next execution boundary

The [structural checker](../00_admin/check_external_qualification_and_design_v1_0.py) passes frozen-input hashes, unique identities, source aliases and label unions, pilot exclusion, byte/recording/group caps, calendar-date and identity separation, fold class counts and prospective arm membership. Its [report](../07_logs/part_85_86_integrity_checks.json) distinguishes byte/header checks from same-parser schema evidence. No independent researcher replication is claimed.

Task 9 will acquire only the frozen 113 objects, verify content, apply unchanged quality gates, and recheck every fold before any fit. A parse/quality exclusion will not trigger a replacement or a new seed. The prospective membership file gives exact identities and class-weight fractions before those exclusions. If admission gates fail, preserve the stopped outcome. If they pass, perform only the nine declared fits and parameter/metric checks, then stop.

This batch completes tasks 7 and 8. It produces a reviewable external test design, not external model results. It does not reopen the no-go decision on a novel-method claim, establish novelty, or demonstrate an unmanned fighter system. The defensible present scope is offline unarmed UAV fault-monitoring research.
