# Part 72: a shared-label bound resolves a comparison that marginal subtraction cannot

2 December 2026. I applied the exact solver to frozen U and W scores from the previous study. No model was fitted. U includes the explicitly unlabelled training sequence under assumed-zero labels; W uses the class-mass control. Here the question is uncertainty in **evaluation onset labels**, a different issue from the unknown training recording's true condition.

I restored the 144 previously excluded boundary rows, giving 47,111 evaluation rows from 46 released sequences. The explicitly no-ground-truth sequence remains excluded. Each of 36 time-ordered sequence bands has four ambiguous grid rows and five allowed suffix choices. The contract permits 5^36 joint label assignments. Bounds are computed within the original 12 session units, with unchanged held-out models and no pooled cross-fit ranking as the primary result.

The symmetric 0.2-second mask is a **hypothetical sensitivity contract** inherited from our earlier exclusion rule. It is not an empirically calibrated uncertainty interval, a translation of a one-sided timestamp-delay statement, or a guarantee about physical events. Outside-band labels are held at source values; physical truth is not independently certified.

| Macro AUC(U)-AUC(W) quantity | AUC percentage points |
|---|---:|
| Reference source-onset difference | -0.164269 |
| Separate marginal AUC bounds, then subtract | [-0.569766, +0.241823] |
| Exact paired interval, shared feasible labels | **[-0.176923, -0.152029]** |

Interval endpoints in the tables are rounded outward to six decimal places in percentage points; exact rational values are retained in the result JSON.

The separate-bound outer interval crosses zero and cannot establish a ranking. The exact paired interval is entirely negative: **W has higher macro AUC for every feasible onset assignment under this contract**. The paired interval is 32.603 times narrower. This is not a general claim that W is a better detector; previous AP comparisons use a different metric and showed heterogeneous effects.

Across individual sessions, three intervals certify higher AUC for U, five certify higher AUC for W, and four do not certify a strict sign. All are shown rather than selecting only favourable sessions.

![All sessions and macro comparison](../05_figures/paired_onset_auc_bounds_v0_1/paired_onset_bounds.png)

## Endpoint-only checks can miss a sign change

In six sessions, the two global corners do not cover a true endpoint. The 2018-10-18-11 session is particularly informative:

| Evaluation of that session | Difference in AUC percentage points |
|---|---:|
| Range from all-earliest/all-latest global corners | [-0.005078, -0.001390] |
| Exact range across allowed onset combinations | **[-0.017575, +0.010904]** |

Both global corners are negative, but a permitted combination gives a positive difference. This example was identified after solving every session and is a diagnostic illustration, not a held-out hypothesis test. It demonstrates why those two corners are insufficient to certify the sign for this finite problem.

## Verification

The independent real-data checker exhaustively enumerated all 18,460 within-session onset assignments across the 12 sessions. It confirmed both endpoints for the paired and two marginal bound modes. Seventy-two endpoint witnesses were independently evaluated by separately implemented rank-based AUC calculations. Reference labels were feasible, all model hashes were unchanged, and a separate feature-dependent checker reproduced all 47,111 newly exported score rows exactly.

The primary DP required 1,140 transitions across sessions. The actual sessions are small enough for exhaustive verification; polynomial scaling follows from the derivation, not an unperformed large-scale speed benchmark. I did not claim a measured speedup over the checker.

Artifacts: [result](../06_experiments/results/paired_onset_auc_bounds_v0_1/result.json), [all session intervals](../06_experiments/results/paired_onset_auc_bounds_v0_1/session_bounds.csv), [detailed states and witnesses](../06_experiments/results/paired_onset_auc_bounds_v0_1/session_bound_details.json), [exhaustive verification](../07_logs/part_72_real_exact_bound_checks.json), [score reconstruction](../07_logs/part_72_score_export_checks.json).
