# Part 67: class mass does not reproduce the effect; robust benefit is unsupported

2 December 2026. I completed the single explanatory diagnostic specified in Part 64. The result narrows what I can claim rather than establishing a new algorithm.

| Arm | Mean AP across the same 12 original session units |
|---|---:|
| Q: quarantine unknown | 0.7684863520 |
| U: include unknown as zero | 0.7836260928 |
| W: match class mass without unknown features | 0.7682124714 |

The primary U-minus-W mean difference is **+1.5414 AP percentage points**. W-minus-Q is -0.0274 points, so this particular class-mass control does not reproduce U's mean increase. All three arms have identical training-only preprocessing. This addresses the specific explanation raised in Part 63; it does not prove the unknown sequence's physical label, isolate every possible feature-distribution mechanism, or establish a causal health effect.

The mean is an incomplete description:

- Median U-minus-W: **+0.0015 AP percentage points**.
- Six session effects are positive, four negative and two tied within 1e-12.
- Largest positive: 2018-07-30-16, **+25.8240 points**.
- Largest negative: 2018-09-11-15, **-6.9252 points**.
- Removing the largest positive session changes the mean to **-0.6662 points**.
- The full leave-one-session mean range is [-0.6662, +2.3111] points. It is descriptive influence, not a confidence interval.

Pooled secondary AP is 0.618750 for U versus 0.598945 for W, but pooled ROC-AUC is lower for U: 0.748768 versus 0.752228. Pooled scores come from different fitted models, so these pooled rankings remain secondary. AP is not accuracy, and neither aggregate establishes a universally better policy.

![All arm scores and all primary session effects](../05_figures/alfa_class_mass_control_v0_1/class_mass_control.png)

The [independent checker](../00_admin/check_alfa_class_mass_control_v0_1.py) reconstructs all 36 model predictions without fitting, checks 1,692 membership records, all 36 session metric rows, three pooled metric sets and the paired/influence summaries. Maximum prediction difference is zero. Maximum independently reconstructed objective gradient is 7.93e-16. Preprocessing arrays are exactly identical across the three arms within each holdout. The [check report](../07_logs/part_67_class_mass_control_checks.json) is retained.

Q predictions also agree with the earlier ridge solver within 2.87e-14, and Q's primary session macro AP is unchanged. A tiny pooled AP difference from the earlier solver is retained in the numeric records and is not presented as an improvement. Checks are separate calculations in one workspace, not independent personnel review.

## Contribution decision after the control

I can defend this bounded empirical statement: **On this released ALFA evaluation, assuming the explicitly unlabelled recording is normal changes held-out ranking beyond the specified class-mass reweighting control, but the average favourable direction is concentrated in one session and reverses under its deletion.**

I reject a robust favourable recording-specific effect, a universal inclusion/quarantine recommendation and any claim to know the unknown recording's true health. I retain the measured, heterogeneous sensitivity as the result. Generic weighting, quarantine and provenance rules are existing tools; this experiment does not establish a new method or priority over all previous empirical studies.

The fixed-control model branch is now closed under its stopping rule. I will not add stronger models or more generic audit batches to manufacture novelty. The material can support a narrow empirical reproducibility case study, with novelty/venue suitability assessed separately; it cannot support the original claim of a complete unmanned fighter development solution. Compilation of that broader claim remains unjustified.
