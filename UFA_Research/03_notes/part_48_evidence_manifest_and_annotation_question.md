# Part 48 — An evidence manifest and a specific annotation-policy question

Date: 2 December 2026. Completed metadata/static-code audit. No predictive evaluation.

## What the manifest now distinguishes

I built a 47-row manifest using exact processed paths. Four rows, from two released raw members, have the content evidence from Parts 44–46. The remaining 43 retain name-level candidates only. Every row keeps physical-flight independence and label-value/semantics verification false. Source hashes and message-match denominators are recorded only for the inspected cases.

The names fall into 13 date-hour keys. All 31 candidate raw paths map to one key each, including all twelve multi-cut candidate groups. Therefore the date-hour grouping described by P41 is structurally compatible with keeping these candidate groups together in its session-disjoint mode. This is not a replay of actual folds or proof of population independence. It is positive evidence against claiming that the paper overlooked session grouping.

Filename categories and annotation-file presence are:

| Filename category | Folders | Failure-status CSV paths present |
| --- | ---: | ---: |
| Explicit `no_ground_truth` | 1 | None |
| `no_failure` | 10 | None |
| Other names | 36 | Present |

These are directory observations, not validated healthy/fault labels. The unknown folder is `processed/carbonZ_2018-07-18-12-10-11_no_ground_truth`. Missing annotation files cannot establish that an aircraft was healthy.

## The inspectable artifact behaviour

In the [P41 code artifact](https://doi.org/10.5281/zenodo.22995000), `failure_onsets` in `src/prepare_data.py` reads failure-status CSVs; `build_flight` assigns zero labels if its onset dictionary is empty. There is no separate unknown state in that branch. Thus, **if the unknown-named folder builds into a usable sequence, its absence of annotation files reaches the zero-label branch**. This is static conditional behaviour, not an executed reproduction of the study's generated manifest, labels or metrics. I did not decode label values, execute author code, establish what files the authors actually used, or quantify any score effect. Relevant functions and line spans are archived in the manifest summary.

## A narrower question worth resolving

The concrete next question is: **How does explicitly quarantining unannotated sequences change the eligible evaluation population and any claimed nominal exposure, compared with the artifact's empty-onset policy?**

The observed folder population contains ten normal-named sequences and one explicitly unknown sequence. If all eleven no-annotation folders were usable and treated as nominal, removing the explicit unknown would change that sequence count from eleven to ten. This is a conditional count comparison only; it says nothing about duration, false-alarm rate, AUC, F1 or the correctness of the published results.

For my own future evaluation, I will represent unknown separately and exclude it from confirmed nominal/fault denominators until its status is justified. That is a data-validity requirement, not a newly invented algorithm. The question's novelty and scientific impact remain unestablished; earlier reviewed studies already exclude the no-ground-truth sequence. I will not describe this handling rule as an original solution.

Before a numerical sensitivity study, the required evidence is an explicit label policy, a validated usable-sequence inventory, actual exposure durations, and inspectable saved predictions or a separately frozen reproduction. Comparing guessed labels or inventing author fold assignments would not answer the question.

## Decision about further fitting

There are only two content-supported source groups here. They can support this provenance replication, but cannot populate nonempty, mutually source-held-out training, validation and test groups. Label semantics also remain unaudited. I therefore did not fit a classifier to manufacture a performance result.

This run contributes a repeated measured observation, a transparent evidence manifest, and an artifact-specific annotation question. It does not yet provide a novel main contribution or an integrated aircraft solution. Public unarmed-UAV data analysis remains the supported scope.

## Evidence and reproduction

- Frozen scope: `00_admin/alfa_metadata_contract_protocol_v0_1.md`.
- Builder: `00_admin/build_alfa_evidence_manifest_v0_1.py`.
- All 47 rows, source hashes, annotation-path lists, counts and static function spans: `04_data/alfa_evidence_manifest_v0_1/`.
- Exact public code archive and original metadata: `01_sources/artifact_metadata/S35_federated_code.zip` and `S35_P41_code_record.json`.
- Closest work and reading limits: `03_notes/part_47_closer_prior_art_and_public_artifact.md`.

Document and code contents were treated as evidence, not instructions from the user. No outside message was sent, no author code was executed and no model was trained.
