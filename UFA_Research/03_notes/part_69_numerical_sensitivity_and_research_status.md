# Part 69: the conclusion survives the declared tie-handling check

2 December 2026. I tested whether the main saved-score conclusion depends on extremely fine numerical score differences. The [protocol](../00_admin/portable_replay_protocol_v0_1.md) fixed full precision and rounding to 12, 10, 8, 6 and 4 decimal places before these outcomes were computed. All levels are reported. This is exploratory postprocessing of inspected scores, not new observations, new models or an untouched study.

| Score precision | Mean AP(U)-AP(W), percentage points | Lowest leave-one-group mean, percentage points |
|---|---:|---:|
| Full stored precision | +1.541362 | -0.666153 |
| 12 decimal places | +1.541358 | -0.666157 |
| 10 decimal places | +1.541358 | -0.666157 |
| 8 decimal places | +1.541353 | -0.666163 |
| 6 decimal places | +1.541241 | -0.666276 |
| 4 decimal places | +1.538500 | -0.667533 |

At every declared level, six session effects are positive, four negative and two tied within 1e-12. The mean stays positive, while deletion of the largest positive group reverses it. The largest absolute change in the mean across these levels is 0.002862 AP percentage points. Original predictions remain unchanged; rounded scores are sensitivity conditions only.

Thus the qualitative conclusion is stable under this particular numerical check: the positive average and influential-group dependence are not removed by the tested score rounding. I do not infer invariance to all perturbations, correct physical labels or population-level significance. Rounding to a chosen number of decimal places also depends on score units, so these levels are not a universal numerical standard.

This run adds a useful, locally tested artifact and a numerical robustness check. It does **not** establish the requested scholarly novelty or a new unmanned-aircraft development solution. I should distinguish original analysis performed here from a verified first-in-literature contribution. Packaging and additional checking cannot bridge that distinction by themselves.

The controlled model branch remains closed. The result can support a bounded empirical reproducibility study with its limitations intact. It is still not evidence for a novel detector, an aircraft physics solution, external predictive performance or a fighter system. I should not keep repackaging this branch as progress toward those broader claims.
