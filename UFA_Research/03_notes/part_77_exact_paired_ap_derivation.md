# Part 77: Exact paired average-precision bounds

I extend the fixed-score onset analysis to average precision (AP). This is offline fault-monitoring evaluation on public unarmed UAV data. No control, targeting or aircraft development is demonstrated. I use automated assistance for mathematics, implementation and checking.

## Metric and algebra

For descending-score tie blocks b, let p_b be positives in that block, T_b cumulative positives through it, R_b its ending rank, and P the total positives. Non-interpolated AP is

`AP = (1/P) sum_b p_b T_b / R_b`.

The numerator is a quadratic polynomial in binary labels. For row i with block-end rank R_i, its diagonal contribution is `y_i/R_i` because `y_i^2=y_i`. For a pair i,j, the coefficient of `y_i y_j` is

`(1 + indicator(s_i=s_j)) / max(R_i,R_j)`.

An unequal-score pair occurs once, in the lower-ranked row's cumulative precision. A tied pair occurs twice when expanding the same block's squared positive count. This derives the coefficient directly and handles ties without arbitrary row ordering.

I set all uncertain rows to zero in the baseline. If a block contains K_b fixed positives, with K_before above and K_h below, its baseline contribution is `K_b(K_before+K_b)/R_b`. The uncertain-row linear coefficient after substituting fixed labels is

`(1 + K_before + 2K_b)/R_b + sum_(h below b) K_h/R_h`.

I construct these coefficients separately for the two scorers, using one common integer denominator equal to the LCM of both scorers' block-end ranks. Their difference is the numerator of paired AP difference, divided by the same label-dependent P. Unlike AUC, the objective contains cross-products between unknown labels. The earlier linear-cost count-state AUC DP cannot simply be reused.

## Exact finite computation

Every allowed onset band supplies suffix choices from zero through its length. Precomputed unary and cross-band choice costs give an exact integer numerator for each complete choice tuple. I enumerate every tuple, divide by its positive count, and compare candidates by cross-multiplication. I save exact rational extrema and attaining tuples for each model and their paired difference.

The extrema are attained because the feasible set is finite and fully enumerated. This is an exact finite solver, not a claim of an efficient general-purpose AP optimizer: assignment count is `product_g (band_length_g+1)`, exponential in band count. The default cap is one million assignments per invocation. Oversized contracts are rejected rather than approximated. Group order is supplied by the caller's temporal contract; the metric solver does not independently validate timestamps.

## Checks before real outcomes

The deterministic fixture schedule has 100 cases, including ties, varying positive counts and zero bands. A separate direct rational definition checks all 931 assignments, all three bound modes and 600 attaining endpoints. Three invalid-contract/cap checks pass. Seed 20261203 is a fixed integer seed, not an acquisition date. These checks use different implementations in the same automated research process; they are not independent human replication.

Protocol: `00_admin/paired_onset_ap_protocol_v0_1.md`. Solver: `06_experiments/paired_onset_ap_bounds_v0_1.py`. Fixture report: `07_logs/part_77_ap_fixture_checks.json`.
