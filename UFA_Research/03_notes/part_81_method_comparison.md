# Method comparison for uncertain fault onset evaluation

3 December 2026. Task 3 compares the six reviewed primary works with five project calculations. Two unread close leads remain explicitly unknown. I organize the methods by target, assumptions, computation, guarantee, cost and limitations. This table is a synthesis of the existing full-text review and local code; no new model or empirical experiment is introduced.

The targets differ across methods. A fair quantitative comparison must align the score vectors, rows, metric, feasible label set and information available to each method. Statistical coverage additionally needs a compatible sampling design. Reading a theorem or reproducing a finite metric does not establish its assumptions for UAV data.

For finite feasible label sets, a range reports its minimum and maximum. Intermediate values need not all be attainable. An outer enclosure can also have unattainable endpoints, so it must be distinguished from a sharp range.

The published-source entries describe reviewed papers and one technical note. Project rows describe checked implementations. Access-gap rows make no claim about capabilities absent from the unread works. [Task 2](part_80_closest_methods_full_text_review.md) and the [reading inventory](../04_data/closest_methods_review_v0_1/reading_inventory.json) retain version and coverage details.

## Targets and assumptions

| Method | Target | Inputs and assumptions |
| --- | --- | --- |
| Li 2026 Appendix D | Fixed-score or paired AUC completion endpoints. | Frozen ranks; revealed labels; known total cases; common completion. |
| Carterette et al 2006 | Compare AP using incomplete relevance judgments. | Common unknown binary relevance; probability assumptions for probabilistic stopping. |
| Moffat et al 2007 | Distinguish retrieval systems using rank-biased precision. | Rankings, judged relevance and a user-persistence parameter. |
| Yilmaz and Aslam inferred AP note | Estimate complete-judgment AP from sampled assessments. | Known pool membership and sampled relevance judgments. |
| Scharwaechter and Mueller 2020 | Evaluate point anomalies with temporal tolerance. | Event labels, thresholded scores, tolerance and a permutation null. |
| Adams and Marlin 2017 | Learn classifiers from noisy event timestamps. | Features, ordered timestamps, latent labels, count and timing-noise models. |
| Project unordered paired AUC | Sharp paired AUC range allowing any labels on the specified ambiguous rows. | Frozen paired scores; fixed labels elsewhere; every ambiguous subset allowed; both classes in every feasible assignment. |
| Project ordered paired AUC | Sharp paired AUC range over monotone onset choices. | Same fixed scores and outside labels; disjoint ordered bands allow zero prefix and positive suffix; hypothetical timing contract. |
| Project ordered paired AP | Sharp tie-block AP difference over the same ordered onset labels. | Fixed paired scores, monotone bands, fixed outside labels and at least one positive in every assignment. |
| Project separate marginal outer range | Outer enclosure of the difference from separate model ranges. | Each model uses the identical ordered feasible set, but its extrema can use different label vectors. |
| Project two global onset corners | Check the all-earliest and all-latest onset assignments only. | Same ordered bands, but no mixed choice of early and late bands is examined. |
| Bag Design aggregate-label lead | Unknown: primary methods unread | Unknown: primary methods unread |
| Yilmaz and Aslam CIKM 2006 article | Unknown: primary methods unread | Unknown: primary methods unread |

## Calculations and guarantees

| Method | Calculation | What is established |
| --- | --- | --- |
| Li 2026 Appendix D | Sort midranks or midrank differences; take required remaining positives. | Sharp fixed-total completion endpoints; sampling intervals require additional design assumptions. |
| Carterette et al 2006 | Quadratic paired AP; sufficient sign rule; judgment selection and probabilistic approximation. | Sufficient sign condition differs from subsequent probability-based stopping. |
| Moffat et al 2007 | Known contribution plus residual; static or adaptive judging. | Residual bounds remaining contribution; projected values use extrapolation. |
| Yilmaz and Aslam inferred AP note | Estimate precision at relevant ranks, with smoothing. | Sampling-based estimator, not a worst-case onset range. |
| Scharwaechter and Mueller 2020 | Tolerant confusion counts; simulated precision and recall nulls. | Statistical interpretation depends on the chosen null; not latent-onset bounds. |
| Adams and Marlin 2017 | Marginal likelihood with dynamic-programming posterior inference. | Exact inference under the model, not distribution-free evaluation bounds. |
| Project unordered paired AUC | Condition on added positive count k; sort doubled-rank differences; evaluate extrema over every k. | Exact rational endpoints for this finite label contract; no statistical coverage. |
| Project ordered paired AUC | Dynamic program stores minimum and maximum linear rank contribution for each added-positive count; then optimizes the count-dependent ratio. | Exact attained rational extrema and witnesses; conditional on the declared product feasible set. |
| Project ordered paired AP | Exact integer quadratic costs; enumerate all suffix-choice combinations; retain attaining rational endpoints. | Sharp finite-contract endpoints. Distinct direct-metric checks use exact small cases and endpoints, plus float64 exhaustive real enumeration. |
| Project separate marginal outer range | Subtract model B upper from model A lower, and model B lower from model A upper. | Contains every common-label difference; endpoints need not be jointly attainable. |
| Project two global onset corners | Evaluate the paired metric on two label vectors. | Two feasible examples; generally not an outer bound or a complete sign certificate. |
| Bag Design aggregate-label lead | Unknown: primary methods unread | Unknown: primary methods unread |
| Yilmaz and Aslam CIKM 2006 article | Unknown: primary methods unread | Unknown: primary methods unread |

## Computational cost and limitations

| Method | Cost description | Limitations |
| --- | --- | --- |
| Li 2026 Appendix D | Sorting plus cumulative sums for this subroutine; not the main oracle-order search. | No onset suffix constraint in this subroutine; total cases fixed. |
| Carterette et al 2006 | Section 4.5 reports O(R squared n squared) implementation complexity. | Truncated rankings in implementation; probability and tie conventions need alignment. |
| Moffat et al 2007 | Candidate weights aggregate across systems; depends on judging strategy and budget. | Different metric and utility model; projected values are not unconditional residual bounds. |
| Yilmaz and Aslam inferred AP note | Prefix counts permit a pass over a presorted ranking. | Boundary ambiguity is not documented random pool sampling; note differs from P52. |
| Scharwaechter and Mueller 2020 | Reported simulation uses 10,000 permutations; grids and sequence length affect cost. | Point-event null is not established for persistent UAV fault sequences. |
| Adams and Marlin 2017 | Inference O(L M squared); experimental binary-count case O(L M). | Training repeats inference; mobile-health timing noise does not calibrate UAV onsets. |
| Project unordered paired AUC | Rank sorting O(N log N), coefficient sorting O(B log B), then B+1 count evaluations; integer arithmetic costs extra. | Allows patterns excluded by the monotone-onset contract; does not test whether that contract is physically justified. |
| Project ordered paired AUC | After sorting, arithmetic state transitions sum over bands of (B_previous+1)(b_g+1). Suffix-cost preparation and witness-tuple copying add overhead. | No physical calibration or population guarantee. Temporal ordering added only 0.6484% width reduction in the recorded AUC ablation. |
| Project ordered paired AP | S = product(b_g+1), exponential in band count. After potential preparation, each scorer uses G unary and G(G-1)/2 cross-band contributions per assignment. Default cap 1,000,000. | Potential preparation and large-integer costs also matter. Basic quadratic paired AP is prior work. AP temporal-order increment is unmeasured. |
| Project separate marginal outer range | Cost of obtaining two marginal ranges plus constant-time endpoint subtraction; existing AP enumeration obtains all modes together. | Width improvement from replacing this range measures shared-label coupling, not the incremental effect of temporal order. |
| Project two global onset corners | Two metric evaluations; rank sorting can be reused. | Missed an exact AUC endpoint in six of twelve sessions; not interchangeable with exact optimization. |
| Bag Design aggregate-label lead | Unknown: primary methods unread | Access gap; secondary descriptions cannot establish verified technical differences. |
| Yilmaz and Aslam CIKM 2006 article | Unknown: primary methods unread | Four-page P55 technical note does not substitute for this unread full article. |

## Role in a fair comparison

| Method | Comparison role | Basis for cost statement |
| --- | --- | --- |
| Li 2026 Appendix D | Closest AUC foundation; condition our unknown count before comparison. | Structural algorithm reading, not a timing replication. |
| Carterette et al 2006 | Closest AP foundation; not established as a sharp onset solver. | Paper notation S renamed R for systems; not an end-to-end benchmark. |
| Moffat et al 2007 | Conceptual evaluation-bound precedent, not an interchangeable AP baseline. | No comparable wall-time or universal complexity claim adopted. |
| Yilmaz and Aslam inferred AP note | Related estimator; incompatible assumptions prevent direct superiority claims. | Prefix-pass cost is my implementation inference, not a quoted theorem. |
| Scharwaechter and Mueller 2020 | Different evaluation target; timing-tolerance concern already studied. | Reported simulation budget, not comparable runtime. |
| Adams and Marlin 2017 | Prior temporal-noise learning; not a frozen-score evaluation baseline. | Published inference cost, not total training cost. |
| Project unordered paired AUC | Fair same-score ablation of temporal order; uses an established AUC foundation. | Code inspection; arithmetic-operation description excludes big-integer and rational-comparison costs. |
| Project ordered paired AUC | Specific constraint implementation; neither generic paired AUC nor dynamic programming is established as a new contribution. | Code-derived transition count; not a bit-complexity theorem. Stored witnesses require more than one scalar per state. |
| Project ordered paired AP | Exact constrained calculation; not a polynomial AP solver or established new method. | Code inspection. Recorded run evaluated 18,460 assignments; timing is not a cross-method speed comparison. |
| Project separate marginal outer range | Valid reference enclosure when rows, score vectors, metric and feasible set match. | Arithmetic construction and existing runners; do not count marginal solves twice when reusing a joint enumeration. |
| Project two global onset corners | Incomplete sensitivity heuristic; report its failure rather than treating it as a valid bound. | Two-point calculation, not enumeration of all per-band combinations. |
| Bag Design aggregate-label lead | Unresolved close lead; no absence-of-feature claim permitted. | Unknown; primary methods unreviewed. |
| Yilmaz and Aslam CIKM 2006 article | Unresolved article-level comparison; do not infer missing capabilities. | Unknown; primary methods unreviewed. |

## How to interpret the cost statements

For project calculations, N is the number of evaluation rows, B the number of ambiguous rows, G the number of bands, b_g the size of band g, and B_previous the total ambiguous rows in earlier bands. S denotes the AP enumeration size. R in the Carterette row is its number of retrieval systems; it renames that paper's S to avoid conflating two different quantities. Adams and Marlin use L instances and M event timestamps.

The project AUC dynamic program has polynomially many count states for the specified disjoint suffix choices. The transition formula counts arithmetic operations, with extra cost for suffix preparation, arbitrary-precision integers and copied witness tuples. The AP implementation enumerates an exponential number of band combinations. Its potential construction, integer denominator size and exact comparisons also consume resources. A small recorded AP runtime does not establish general scalability.

Li's fixed-total sorting subroutine must be distinguished from the main paper's broader search over oracle rankings. I do not assign that sorting subroutine the broader search's factorial cost. The Adams inference complexity must similarly be distinguished from the total cost of training through repeated likelihood evaluations. None of the costs in this table constitutes a matched hardware and workload benchmark.

## What the comparison establishes

Common-label AUC rank contrasts and the basic quadratic expression for paired AP have explicit precedents. Our restricted label geometry and exact implementation remain specific features to assess. Feature differences alone do not establish novelty or practical usefulness. The table supplies evidence for the planned task 4 decision without declaring that decision complete.

The separate marginal AUC and AP ranges already use the ordered onset constraint for each model. Tightening them through a paired calculation isolates common-label coupling. The unordered-to-ordered paired AUC ablation isolates temporal ordering. These comparisons answer different questions and must retain their correct attribution. For AP, the incremental contribution from temporal ordering has not been measured.

The two global onset corners are feasible examples. They do not enclose all mixed band choices. Their failure is a limitation of an incomplete sensitivity check, rather than evidence that every simpler method is invalid.

The current timing band is hypothetical, the dataset has already been inspected, and filename sessions are not certified independent flight events. Our exact ranges remain conditional mathematical results. This comparison supports an offline unarmed UAV evaluation study and does not establish an integrated aircraft system.

## Source locations and evidence

- [P54_D: Li 2026 Appendix D](https://arxiv.org/abs/2612.01729v1). Locator: PDF pages 6 and 12, Appendix D. Evidence: [part_80_closest_methods_full_text_review.md](../03_notes/part_80_closest_methods_full_text_review.md).
- [P57: Carterette et al 2006](https://ciir.cs.umass.edu/pubfiles/ir-475.pdf). Locator: Section 3, equations 2 and 3; Section 4.5. Evidence: [part_80_closest_methods_full_text_review.md](../03_notes/part_80_closest_methods_full_text_review.md).
- [P53: Moffat et al 2007](https://www.codalism.com/research/papers/mwz07_sigir.pdf). Locator: Sections 2 to 5, PDF pages 2 to 7. Evidence: [part_80_closest_methods_full_text_review.md](../03_notes/part_80_closest_methods_full_text_review.md).
- [P55: Yilmaz and Aslam inferred AP note](https://www.khoury.northeastern.edu/~vip/study/sampling_files/Jay.Emine_inferredAP.pdf). Locator: Section 2, PDF pages 1 and 3. Evidence: [part_80_closest_methods_full_text_review.md](../03_notes/part_80_closest_methods_full_text_review.md).
- [P49: Scharwaechter and Mueller 2020](https://arxiv.org/abs/2008.05788v1). Locator: Equations 2 and 3, Tables 1 and 2, Section 3. Evidence: [part_80_closest_methods_full_text_review.md](../03_notes/part_80_closest_methods_full_text_review.md).
- [P56: Adams and Marlin 2017](https://proceedings.mlr.press/v54/adams17a.html). Locator: Section 3; main PDF pages 5 and 6; supplement. Evidence: [part_80_closest_methods_full_text_review.md](../03_notes/part_80_closest_methods_full_text_review.md).
- OUR_AUC_UNORDERED: Project unordered paired AUC. Locator: unordered_paired_auc_bounds_v0_1.py. Evidence: [unordered_paired_auc_bounds_v0_1.py](../06_experiments/unordered_paired_auc_bounds_v0_1.py); [result.json](../06_experiments/results/onset_structure_ablation_v0_1/result.json); [part_74_unordered_baseline_checks.json](../07_logs/part_74_unordered_baseline_checks.json).
- OUR_AUC_ORDERED: Project ordered paired AUC. Locator: paired_onset_auc_bounds_v0_1.py. Evidence: [paired_onset_auc_bounds_v0_1.py](../06_experiments/paired_onset_auc_bounds_v0_1.py); [result.json](../06_experiments/results/paired_onset_auc_bounds_v0_1/result.json); [result.json](../06_experiments/results/onset_structure_ablation_v0_1/result.json); [part_74_ablation_checks.json](../07_logs/part_74_ablation_checks.json).
- OUR_AP_ORDERED: Project ordered paired AP. Locator: paired_onset_ap_bounds_v0_1.py. Evidence: [paired_onset_ap_bounds_v0_1.py](../06_experiments/paired_onset_ap_bounds_v0_1.py); [result.json](../06_experiments/results/paired_onset_ap_v0_1/result.json); [part_77_ap_fixture_checks.json](../07_logs/part_77_ap_fixture_checks.json); [part_78_ap_real_checks.json](../07_logs/part_78_ap_real_checks.json).
- OUR_MARGINAL_OUTER: Project separate marginal outer range. Locator: Existing AUC and AP bound runners. Evidence: [run_paired_onset_auc_bounds_v0_1.py](../06_experiments/run_paired_onset_auc_bounds_v0_1.py); [run_paired_onset_ap_v0_1.py](../06_experiments/run_paired_onset_ap_v0_1.py); [result.json](../06_experiments/results/paired_onset_ap_v0_1/result.json).
- OUR_CORNERS: Project two global onset corners. Locator: Earlier AUC global-corner diagnostic. Evidence: [result.json](../06_experiments/results/paired_onset_auc_bounds_v0_1/result.json); [part_72_onset_bound_empirical_result.md](../03_notes/part_72_onset_bound_empirical_result.md).
- [S42: Bag Design aggregate-label lead](https://openreview.net/forum?id=R5trgSDrJp). Locator: Primary methods not read; verification page returned. Evidence: [part_80_search_and_access.json](../07_logs/part_80_search_and_access.json).
- [P52: Yilmaz and Aslam CIKM 2006 article](https://doi.org/10.1145/1183614.1183633). Locator: Publisher metadata only; full PDF request returned HTTP 403. Evidence: [part_80_search_and_access.json](../07_logs/part_80_search_and_access.json).

The [structured comparison](../04_data/method_comparison_v0_1/comparison.json) is the single content source for these tables. The build script checks source hashes, evidence links, unread-source fields and quoted project counts. Automated assistance is recorded; these checks do not represent independent personnel or reproduction of the papers.
