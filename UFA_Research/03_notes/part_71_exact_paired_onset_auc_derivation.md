# Part 71: exact paired AUC bounds with attainable witnesses

2 December 2026. I derive the implemented calculation here. This derivation justifies correctness; it is not a priority claim for rank identities or dynamic programming.

## Assumptions and notation

There are N aligned rows and two fixed, finite score vectors A and B. Larger scores indicate the positive class. Labels outside disjoint ordered ambiguity bands are fixed binary values. Band g has b_g rows ordered in time and may have any zero prefix followed by a positive suffix of length h_g in {0,...,b_g}. The baseline sets all ambiguous labels to zero. Let P0 be its fixed positive count and B_total the total number of ambiguous rows.

The feasible set is the Cartesian product of the allowed band choices. This is a declared constraint set, not a statistical or physical independence claim. Require P0>0 and P0+B_total<N so every feasible labelling has both classes. Otherwise an unconditional ROC-AUC bound is undefined; the implementation rejects the contract.

## 1. Rank identity and cancellation

Let r2_A_i and r2_B_i be twice the ascending average ranks, including half credit for score ties. They are integers. For any common feasible label vector y with P positives,

\[
 AUC(A,y)=\frac{\sum_i y_i r2_{A,i}-P(P+1)}{2P(N-P)}.
\]

The rank sum includes the positive-versus-positive contribution P(P+1)/2; subtracting it leaves positive-versus-negative wins with half credit for ties. This is the usual rank-sum representation, not a new identity.

Subtracting the two AUCs **for the same labels** cancels that correction:

\[
 \Delta(y)=AUC(A,y)-AUC(B,y)
 =\frac{\sum_i y_i c_i}{2P(N-P)},\quad c_i=r2_{A,i}-r2_{B,i}.
\]

Holding P fixed makes the numerator a linear function of labels. The denominator must still be handled when the allowed onset changes P.

## 2. Ordered choices and dynamic programming

Let C be the sum of c_i over fixed-positive rows. For band g, define v_g(h) as the sum of c_i over its last h rows, with v_g(0)=0. Conditional on k added uncertain positives, the exact minimum linear contribution satisfies

\[
 D^{min}_g(k)=\min_{0\le h\le b_g}\{D^{min}_{g-1}(k-h)+v_g(h)\}.
\]

The maximum uses the same recurrence with max. Unreachable states are omitted; the initial state is D_0(0)=0. The final lower endpoint is

\[
 \min_{k\ reachable}\frac{C+D^{min}_G(k)}{2(P0+k)(N-P0-k)},
\]

and the upper endpoint replaces min by max and uses D^max. Searching every reachable positive count is essential: substituting a single assumed prevalence would solve a different problem.

## 3. Why the bounds are sharp

Inductively, each transition appends one allowed suffix to an already feasible assignment; hence every stored value is attainable. Conversely, every allowed assignment has a unique final suffix length and a feasible predecessor, so it appears in the recurrence. For a fixed k, a positive common denominator preserves numerator ordering. Taking extrema over all reachable k therefore gives the exact extrema over the declared feasible set. Saved suffix choices reconstruct labels that attain each endpoint.

For a single scorer, the same recurrence uses its doubled ranks instead of the rank difference, and subtracts P(P+1) before division. This provides separate marginal AUC bounds. Their subtraction interval contains the exact paired interval because every common feasible label is also feasible for each marginal optimisation. It can be wider because the two marginal endpoints need not use the same label assignment.

## 4. Macro aggregation

For the unweighted mean across disjoint sessions, each session has its own fixed score ranks and feasible onset choices. The minimum of the sum equals the sum of session minima, and likewise for maxima, because the contract permits choosing all session witnesses simultaneously. No statistical independence assumption is needed for this finite-set argument. A contract linking onsets across sessions would require a coupled optimiser instead.

## 5. Cost and boundaries of the result

Sorting costs O(N log N). The count-state recurrence is polynomial in the total number of ambiguous rows; the implemented transition count is bounded by O(B_total^2) for bands permitting every suffix length. The current witness tuples use O(G B_total) memory; a score-only recurrence can use O(B_total). Integer rank coefficients and exact rational endpoint comparisons avoid rounding an optimum into a different state.

The solver does not cover overlapping ambiguity groups, multiple transitions in one band, shared physical-event constraints, uncertain scores or retraining for every possible label. It does not turn an unjustified time band into a physical guarantee. Its output is a deterministic identification interval under a stated contract, not a confidence interval.

## 6. Exhaustive falsification checks

I checked 120 deterministic small synthetic cases against direct positive-negative pair counting, including ties, all three bound modes and every allowed label assignment: 3,622 assignments and 720 endpoint witnesses. I also checked rejection of a feasible single-class contract. All passed before real boundary predictions were made.

The retained development schedule finds a simple counterexample to using only the two global onset corners. For scores A=[2,2,5,5,2,3,3,1,3], B=[5,4,2,3,0,3,4,5,5], fixed labels [1,0,0,0,0,0,0,0,0], and bands [2,3,4], [5], [6,7,8] (zero-based indices), the two global corners give -5/8 and 5/16. The true paired range is [-7/9,11/20], attained at suffix counts [0,0,2] and [3,1,0]. This was the first counterexample found in the declared seeded development schedule, not an untouched empirical test.

Implementation: [solver](../06_experiments/paired_onset_auc_bounds_v0_1.py). Checks: [synthetic fixture record](../07_logs/part_71_exact_bound_fixtures.json).
