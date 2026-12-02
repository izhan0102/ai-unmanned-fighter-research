# Part 63: what the existing comparison does not isolate

2 December 2026. I calculated an additional limitation from the already saved training logs, without fitting a model. For each of the original 12 session holdouts, inclusion adds 2,054 assumed-zero rows and leaves the positive count unchanged.

If labelled training has n0 source-zero rows and n1 source-positive rows, its positive fraction changes from n1/(n0+n1) to n1/(n0+n1+2054). Across the 12 original holdouts this is a reduction of **0.6975–0.8526 percentage points**. These are source-label proportions, not physical anomaly prevalence. The feature distribution and fitted preprocessing statistics also change between the earlier arms.

Therefore the observed AP changes cannot isolate a recording-specific benefit, a semantic correction, or the true condition of the unknown sequence. They measure the total difference between two defined training policies. The earlier descriptive findings remain valid; their causal interpretation is limited. This is a limitation of my study, not a demonstrated error in somebody else's published scores.

An ordinary reweighting control can match the class mass without introducing unknown features. Keep positive-row weights at one and give each known source-zero training row weight (n0+2054)/n0. The total weight becomes n0+n1+2054 and the positive fraction exactly matches inclusion. This does not match the feature distribution or create new independent observations.

I verified those identities using exact rational arithmetic, then reconstructed all 12 training counts independently from the frozen cache. The [calculation script](../06_experiments/calculate_alfa_class_mass_confound_v0_1.py), [per-session data](../06_experiments/results/alfa_class_mass_confound_v0_1/per_session_calculations.csv), and [check report](../07_logs/part_65_decision_evidence_checks.json) are retained. The proposed weighted models have not been fitted; no performance result is implied by these arithmetic checks.
