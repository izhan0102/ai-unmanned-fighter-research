# Evidence outline for UAV fault monitoring evaluation

Working title: **Annotation and Recording Group Sensitivity in UAV Fault Monitoring Evaluation**.

This is a compilation outline for the completed offline studies, not manuscript prose. The central finding is limited: a favourable ALFA average is sensitive to recorded-group composition even throughout the declared onset contract, while a separate recording-level study gives a negative AP comparison for the assumed-negative inclusion policy. The unit and annotation target differ, so the second study is not a quantitative replication of the first. The [scope extension](../../00_admin/compilation_scope_v1_0.md) records this interpretation after both results were inspected.

## Research question and contribution

Explain why treating absent annotation as Normal and choosing a recording aggregate can change a model comparison. State the two questions separately: conditional onset-label sensitivity in ALFA, and recording-level annotation-policy sensitivity in UAV-SEAD. Introduce Q, U and W once, while explaining that their data units and unknown training pools differ between studies.

Describe the contribution as an empirical evaluation with class-mass controls, conditional bounds and group sensitivity. Retain the negative result. Do not introduce an aircraft architecture, new detector or first-in-literature claim. Supported claims are C01 through C09; interpretation limits are C10 through C12 in the claim ledger.

## Closest work and attribution

Use the reference map's six reviewed primary methodological works. Attribute the paired AUC midrank foundation to Li Appendix D and the paired AP quadratic foundation to Carterette and colleagues Section 3. Distinguish estimating incomplete-judgment AP, bounding metric completions, temporal-tolerance scoring and training from noisy timestamps. These targets are not interchangeable baselines.

Identify the full CIKM article and aggregate-label lead as unreviewed; do not infer their capabilities from metadata or secondary summaries. Describe the prior review as targeted, not systematic or exhaustive. Use the complete source-reading records rather than earlier abstract-only entries when stating review depth.

## Data and annotation targets

Use `study_comparison.csv` as Table 1. For ALFA distinguish the original 46,967 evaluated fixed-label rows from the later 47,111-row onset analysis with 144 ambiguous rows. The 2,054 explicitly unknown-label rows never provide evaluation truth. Explain filename-session grouping, the retrospective feature pipeline and the hypothetical timing contract.

For UAV-SEAD describe the 113 frozen identities, the six unchanged quality exclusions, and the 64 labelled plus 43 unannotated admitted recordings. Only labelled recordings are evaluated. Explain alias-level annotation union, quarantine of any Uncategorized identity, pilot exclusion, fixed resource selection, calendar-date components and the absence of verified physical event independence. Use approximate regions only to explain source labels, not as precise onsets.

Table 2 should give the external pre-admission and admitted cohort counts plus all three post-admission fold memberships. Use the frozen manifest and admission ledger, not counts copied from an earlier design-only note.

## Fixed controls and conditional comparisons

Specify the weighted ridge objective and labelled-training-only preprocessing shared across Q, U and W. Explain why W matches U's total and positive mass while excluding unknown-recording features. This isolates the stated mass control; it does not identify unknown health or every causal mechanism.

Present the common-label difference and extrema from the existing derivations, with the same feasible label vector used by both models. State tie-block AP, AUC class requirements, product-set conditions for averaging session endpoints, fixed outside labels and attained endpoints. Distinguish a sharp range from separate marginal subtraction. Attribute existing foundations alongside these equations.

Report the temporal ablation separately from pairing. The large marginal-to-paired width ratio does not measure the incremental temporal advantage. The AP temporal increment is unmeasured. State AP enumeration's exponential cost and the distinction between exact solver arithmetic, float64 full real enumeration and exact endpoint checking.

## Results

Use `results_for_compilation.csv` as the numerical source for Table 3. Present ALFA's original point-label result, hypothetical AP range, dominant-group deletion reversal, opposite-sign macro AUC range, pairing decisions and small temporal increment with their respective units and populations.

Use the saved external fold metrics as Table 4. Present all three Q/U/W AP values, U-minus-W AP and AUC differences, primary equal-fold AP mean, constant-score references and the dependent deletion range. Identify the three empty selected deletion groups that reproduce the baseline and the 46 nonempty views. Keep pooled cross-fit ranking metrics secondary.

Use the figure plan in `artifact_index.json`. Show the existing ALFA per-session AP bounds and external fold/deletion results as separate figures with distinct captions and axes. Do not draw a combined cross-dataset AP-effect forest plot or suggest that the deterministic ranges and deletion spreads are statistical confidence intervals.

## Interpretation and limits

The observed ALFA AP average cannot support a universal inclusion recommendation: deletion reverses it throughout the declared label set, and AUC favours the opposite arm. The external AP result also fails to support that policy on its curated recording target. Neither study establishes why the unknown training contents have their observed effect.

Explain that timing-model uncertainty and group composition are different from physical fault truth and deployment usefulness. The ALFA positive-message spacing audit does not identify the unseen first-message latency. No event-specific physical timing coverage or practical decision margin is established.

Discuss retrospective preprocessing, small dependent evaluation groups, data-driven development history, approximate annotations, curated byte limits, fold-2 quality exclusions, whole-recording summaries and hardware/operating-condition differences. State why effect-size pooling, population intervals, alarm latency and integrated aircraft conclusions are not supported.

## Reproducibility and conclusion boundaries

Link frozen protocols, manifests, exact endpoints, score exports, features, parameters, memberships, exclusions and check reports. Explain which checks are separate arithmetic implementations using shared parsers and sources. Preserve assistance provenance without implying independent human replication. Retain locally ignored source files with hashes and attribution; do not redistribute restricted PDFs or raw logs merely to increase archive size.

Conclude only after the manuscript exists and all numbers, reference coverage, labels and captions have been checked against this ledger. The current stage is ready for bounded report drafting, not a submission-ready novel-method paper. The next action is to resolve the remaining literature and claim-scope decisions before producing manuscript prose.
