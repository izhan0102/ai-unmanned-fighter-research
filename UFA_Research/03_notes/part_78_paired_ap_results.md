# Part 78: Paired AP bounds and a robust group-deletion reversal

I reuse 47,111 frozen score rows from 12 recorded sessions, excluding unknown-label rows, with the same 144 ambiguous rows in 36 four-row onset bands. No model is trained or tuned. The +/-0.2 second sensitivity band is hypothetical: it is not a calibrated physical onset interval, and correctness of fixed labels outside it remains assumed. This is an adaptive same-corpus follow-up.

The exact equal-session macro AP(U)-AP(W) range is **[0.01488813367, 0.01575618856]**, approximately **[+1.489, +1.576] percentage points**. Separate marginal subtraction gives **[0.00885665503, 0.02176896987]**. Common-label bounds are 14.875 times narrower, but both methods already identify the positive macro sign. This width comparison does not isolate temporal ordering. I have not established its incremental AP contribution.

All 18,460 within-session feasible assignments are enumerated; the largest individual session has 15,625 assignments. The exact solver takes about 1.28 seconds in this recorded run, excluding input loading and output serialization. Common-denominator integers reach 10,447 bits. These are observations on this machine and contract, not a general scalability guarantee.

A separate implementation sorts scores and computes cumulative label counts directly. It exhaustively checks all 18,460 assignments using float64 with a declared 2e-12 tolerance, then independently evaluates all 72 saved endpoints using exact rational AP. All checks pass. This distinction matters: real exhaustive verification uses floating point; exact arithmetic independently verifies witnesses and small-case exhaustive fixtures. The solver itself enumerates with exact integers throughout.

## Substantive stress result

I report every one-session deletion rather than selecting a favorable one. Removing session **2018-07-30-16**, the dominant positive contributor, gives an AP-difference range **[-0.00677337139, -0.00628141622]**, approximately **[-0.677, -0.628] percentage points**. The full range is negative for all permitted onset assignments. This strengthens the previous point-label observation: within this label contract, boundary timing cannot rescue a general benefit claim after removal of that recorded group. It does not establish that the group is erroneous or should be excluded from deployment data.

There are four strictly positive session ranges, four strictly negative, three touching/crossing zero and one exact tie. The macro AP sign is also opposite to the earlier macro AUC sign under the same labels and frozen scores. Metric choice and recorded-group composition therefore remain consequential; narrow onset ranges are not evidence of general superiority.

The sharpness follows only from the declared product feasible set. No statistical independence of sessions, calibrated confidence, causal online monitoring, external generalization or aircraft capability follows.

Outputs: `06_experiments/results/paired_onset_ap_v0_1/`; independent report `07_logs/part_78_ap_real_checks.json`; all-session plot `05_figures/paired_onset_ap_v0_1/paired_ap_bounds.png`. Exact fractions and witnesses are retained even when lengthy. The plot was opened and visually checked for readable labels, correct units and inclusion of all sessions.
