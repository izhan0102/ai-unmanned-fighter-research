# Part 54: sensitivity persists, policy superiority remains unsupported

2 December 2026. I completed all 44 planned new fits without solver failures or outcome-driven parameter changes. The reference ridge/session cell reuses 24 earlier fits. All cells evaluate the same 46,967 labelled rows and aggregate AP across the same 12 filename-session units.

| Family / held-out key | Quarantine macro AP | Include macro AP | Mean difference, AP percentage points | Positive / negative / tied session effects |
|---|---:|---:|---:|---:|
| Ridge / session (prior reference) | 0.768486 | 0.784328 | +1.5842 | 6 / 4 / 2 |
| Logistic / session | 0.748413 | 0.766157 | +1.7744 | 7 / 4 / 1 |
| Ridge / date | 0.739451 | 0.759750 | +2.0299 | 5 / 3 / 4 |
| Logistic / date | 0.736456 | 0.754895 | +1.8439 | 7 / 3 / 2 |

Difference means inclusion under the zero-label assumption minus quarantine. AP is average precision, not classification accuracy. The two arms alter the training population, not the evaluation truth. A gain cannot authenticate the unlabelled recording's physical condition.

The positive average is not confined to ridge or to the original session split. However, individual sessions still worsen, and the largest positive effect remains concentrated in 2018-07-30-16. The ridge/date median effect is zero. Removing one session gives mean-effect ranges of [-0.6127, 2.3233], [0.0819, 2.0465], [-0.1114, 2.3371], and [0.1501, 2.0769] percentage points in table order. These are descriptive influence ranges, not confidence intervals; session keys are not certified independent samples.

Pooled ROC-AUC falls under inclusion in all four cells, even while pooled AP rises. Pooled scores originate from different fitted models and are secondary diagnostics. This disagreement and the heterogeneous session effects prevent a universal policy recommendation. The inclusion policy is not established as better; quarantine remains a transparent treatment of unknown labels rather than a claim of maximum predictive score.

Both date-holdout negative controls pass: excluding 2018-07-18 excludes the unknown recording from both arms, and both independently fitted models produce exactly identical predictions on 5,126 evaluation rows. This checks a required implementation invariance; it does not validate labels or generalisation.

I reconstructed training masks, all 2,068 membership records, train-only medians/means/scales and all 44 parameter-based predictions without refitting. Maximum prediction difference was zero. Maximum ridge normal-equation residual was 8.33e-17 and maximum logistic gradient infinity norm was 5.48e-12. Separately implemented ranking calculations matched all 96 primary and 20 secondary metric rows within 1e-12. Earlier reference hashes remained unchanged. This is independent calculation within the same workspace, not independent personnel review.

![All four comparisons and all 48 session effects](../05_figures/alfa_family_date_robustness_v0_1/robustness.png)

I retain the [complete result](../06_experiments/results/alfa_family_date_robustness_v0_1/result.json), [checker](../00_admin/check_alfa_family_date_robustness_v0_1.py), [check report](../07_logs/part_54_robustness_checks.json), fitted parameters, membership logs, prediction scores, and figure numeric data/provenance. Feature values and large source archives remain local with their existing checksums and acquisition records.

The defensible finding is a reproducible, model- and grouping-sensitive consequence of an uncertain-label policy on this corpus. I have not established a novel learning method, a published-paper score error, external generalisation, real-time detection, or an unmanned fighter capability. Compilation remains deferred until the contribution and independent-evidence requirements are resolved.
