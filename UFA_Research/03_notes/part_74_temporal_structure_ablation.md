# Part 74: most of the earlier tightening comes from pairing

2 December 2026. I tested the crucial missing baseline before promoting the candidate's novelty. The earlier marginal AUC bounds already enforced onset order within each scorer's feasible labels. Their 32.6-fold difference from the ordered paired bound measures shared-label coupling: separate marginal extrema can use different onset assignments, while the paired optimisation cannot. It does not measure the incremental contribution of temporal ordering.

The new baseline keeps the same 47,111 score rows, 144 uncertain labels, fixed outside-band labels and 12 session units. It removes the onset order constraint while still requiring both models to face the same labels. For each possible positive count, its numerator extrema select the smallest/largest uncertain rank-difference coefficients. Sorting therefore gives exact unordered paired bounds with attaining witnesses. This is a simple control, not a new algorithm claim.

| Macro interval width | Raw AUC difference |
|---|---:|
| Ordered marginal subtraction, previous outer bound | 0.0081158805 |
| Unordered paired bound | 0.0002505541 |
| Ordered paired bound | 0.0002489295 |

Temporal ordering reduces the interval width by **0.6484%** relative to the unordered paired baseline, a width ratio of only **1.00653**. This percentage is a relative interval-width reduction, not an accuracy improvement. Pairing alone already identifies the same negative macro sign. Temporal ordering resolves **zero additional session signs** on this case study.

The 32.6-fold result is numerically correct for its stated comparator. I must not attribute it to the proposed temporal component or present it as that component's empirical advantage. The substantial real-data effect is primarily shared-label coupling; the incremental evidence for onset ordering is small here.

![Three-way ablation and paired-bound zoom](../05_figures/onset_structure_ablation_v0_1/structure_ablation.png)

Eighty small synthetic checks of the sorting baseline exhaustively considered 2,808 binary assignments and 160 endpoint witnesses before the real ablation. A separate checker then reconstructed all 156 actual session/count states, checked 24 endpoint witnesses with independent AUC calculations and verified interval nesting in all sessions. No model was fitted and no time band or subset was adjusted after this result.

The existing mathematical derivation and endpoint results remain valid. What changes is the attribution and strength of the empirical contribution claim. Data: [ablation result](../06_experiments/results/onset_structure_ablation_v0_1/result.json), [all sessions](../06_experiments/results/onset_structure_ablation_v0_1/session_ablation.csv), [independent checks](../07_logs/part_74_ablation_checks.json).
