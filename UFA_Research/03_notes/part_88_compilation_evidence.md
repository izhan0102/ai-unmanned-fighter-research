# Task 10 compilation evidence and remaining gates

4 December 2026. I assembled an [evidence outline](../09_compilation/v0_1/paper_outline.md), twelve-claim ledger, 31 numerical facts, study comparison, reference coverage and figure plan. No model was fitted and no full manuscript was written. The combined working title is **Annotation and Recording Group Sensitivity in UAV Fault Monitoring Evaluation**; the [scope extension](../00_admin/compilation_scope_v1_0.md) records the title and interpretation after both studies' outcomes were inspected.

## What the evidence supports

The original ALFA control evaluates 46,967 fixed-label rows and gives a mean AP(U)-AP(W) of approximately +1.5414 percentage points. The later onset analysis adds 144 ambiguous boundary rows, giving 47,111 rows. Its paired AP range is approximately [+1.4888, +1.5757] points when rounded outward to four decimals. Removing the dominant session gives an entirely negative range, [-0.6774, -0.6281] points with the same outward rounding. These are deterministic ranges under hypothetical timing assumptions, not measured physical-onset coverage.

The ALFA AUC range has the opposite sign to AP. Pairing adds comparison decisions, but temporal ordering adds no further zero-margin AUC session winners and only about 0.6484 percent additional width reduction. The 32.6-fold marginal-to-paired comparison must not be attributed to temporal ordering. The incremental AP effect of temporal ordering remains unmeasured.

The external recording study admits 64 labelled and 43 unannotated recordings after six unchanged exclusions. AP(U)-AP(W) averages -5.1472 points, negative in every fold and all 49 selected group-deletion means. Only 46 deletions remove admitted labelled data; three empty selected groups reproduce the baseline. AUC does not worsen in every fold. The different annotation targets, feature definitions and evaluation units prevent effect-size pooling or a direct numerical replication claim.

Together these observations support a bounded account of annotation assumptions, class-mass controls and composition-sensitive evaluation. They do not establish the unknown contents' physical health, the cause of the effects or a generally better policy. Both completed fitting branches remain closed under their stopping rules.

## What is now prepared for compilation

The [claim ledger](../09_compilation/v0_1/claim_evidence.csv) links every statement to source artifacts and necessary limits. The [numerical table](../09_compilation/v0_1/results_for_compilation.csv) uses explicit AP/AUC percentage-point units and source JSON pointers. The [study comparison](../09_compilation/v0_1/study_comparison.csv) separates row-level development, fixed-score onset analysis and whole-recording evaluation. The [reference map](../09_compilation/v0_1/reference_map.csv) distinguishes six complete primary methodological readings from source-specific reviews and two unread leads.

The [artifact index](../09_compilation/v0_1/artifact_index.json) preserves source hashes and assigns existing figures to results or appendices. The [consistency checker](../00_admin/check_compilation_evidence_v0_1.py) checks traced values, exact signs, populations, exclusions, source scopes and links without fitting or rerunning completed experiments. This checks the compilation against its evidence; it does not independently verify every paper or physical label.

## What remains before a final manuscript

The evidence outline is complete, but the novelty objective remains unmet. The full CIKM article and aggregate-label lead remain unreviewed. Access resolution must use ordinary permitted channels; unread sources cannot be assigned invented capabilities. Even complete access would not, by itself, establish a distinct contribution.

Before drafting manuscript prose, decide whether the intended contribution is the bounded empirical study the evidence supports. Keep assistance provenance and the distinction between separate calculations and independent human replication accurate. Then select an appropriate empirical-study venue, check its current requirements, prepare the manuscript and references, and render and verify its tables, equations and figures. No venue or acceptance prospects have been assessed in this task.

A physical-onset claim would require additional reference timing and clock evidence absent from these files. An integrated aircraft claim would require a different body of research and validation. Neither gap is resolved by polishing this compilation. The next work should address a stated evidence or contribution gap, rather than launch an unrestricted model search.
