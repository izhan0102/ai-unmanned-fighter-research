# Frozen finite construction stress run

Date: 30 November 2026.

I saved the construction/mutation protocol before generation and left all source-frozen v2.4 subject files unchanged. The generator imports no subject parser/checker/scorer, renders sixteen families over 36 contexts, and labels arithmetic with Decimal. Deduplication yields 510 instructions from 576 raw combinations, with no exact old development strings. The set remains common-author synthetic material with known constructions, not an independent natural-language holdout.

The dataset has 390 construction-labelled cases, 120 unlabelled boundary cases and 1,800 authored candidate responses. All input/reference/candidate files were saved before execution. A separate Fraction calculation agrees with stored numeric conversions. The frozen recognizer agrees on all 390 labelled cases and is unresolved on all 120 boundaries; there are no case runtime errors. Four checkers are compared without inference, repair or retries.

Among 1,680 labelled candidates, the frozen checker retains 390 correct answers and flags 1,290 mutations. The original checker releases 72 incorrect candidates (48 dropped-hundreds, 24 ignored non-creation) and withholds 132 correct ones. Counts are conditional on the finite chosen constructions/mutations, not model error rates or a general correctness guarantee. The nine original unsupported instructions and raw model scores remain unchanged.

I retained one full recognition trace per case and compact per-candidate decisions, avoiding repeated traces per mutation. Source/dependency snapshots, before-run hashes, empty failure list, per-family metrics, numeric checks and post-run hash/metric verification are archived. The graph is visually reviewed. No novel method, independent annotation, statistical generalisation, aircraft experiment or additional LLM benefit is established.

Final report verification and repository publication preparation: 1 December 2026 (Asia/Calcutta). The original 30 November protocol and source-frozen run metadata are preserved; the calendar update is not a reason to change their bytes or rerun the experiment.
