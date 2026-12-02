# Part 53: fixed model-family and grouping sensitivity

2 December 2026. I examine whether the Part 52 data-policy effect survives a second standard statistical family and a coarser grouping rule. This is offline evaluation research using public unarmed UAV recordings. Earlier same-corpus outcomes were already visible; this is development robustness, not untouched confirmation.

I froze the [protocol](../00_admin/alfa_family_date_robustness_protocol_v0_1.md), code hashes and four synthetic logistic-solver fixtures before the new study fits. I retained the previous 24 ridge/session fits as a reference and fitted 44 new models: 24 logistic/session, 10 ridge/date and 10 logistic/date. Four fixture fits are separate from these counts. Qwen weights were neither trained nor downloaded in this batch.

For every block I compare quarantine of the explicitly unlabelled recording with inclusion under its released zero-label assumption. That assumption is a sensitivity condition, not a verified healthy state. The 46,967 labelled evaluation rows and 144 excluded annotation-boundary rows remain fixed. All preprocessing statistics come from training rows. The 52 source-derived predictors are unchanged; this export contains no nonfinite cells, so the imputation fallback is not empirically tested.

The ridge objective is mean squared loss with fixed penalty one. Logistic regression minimises mean binary cross-entropy plus one-half the squared coefficient norm, with an unpenalised intercept. I use its raw linear score for ranking. Equal numerical penalties across the two objectives do not establish equal effective model capacity. These are standard baselines, not a new algorithm or a family search.

The original split holds out each of 12 filename date-hour keys. The stricter split holds out each of five filename date keys. Neither key proves separate physical flights, vehicles or independent environments. Under either split the unlabelled recording is excluded from training when its own key is held out. Consequently, holding out 2018-07-18 yields identical training sets in both arms: a predetermined negative control.

I keep the original 12 session-level AP units for primary aggregation under both split rules. Changing both split and aggregation weights at once would confound interpretation. Date-level and pooled metrics remain secondary. Offline source preprocessing uses within-sequence forward/backward filling, so these experiments do not establish causal online detection.

Executable records: [runner](../06_experiments/run_alfa_family_date_robustness_v0_1.py), [solver](../06_experiments/offline_logistic_methods_v0_1.py), [fixture results](../07_logs/part_53_logistic_solver_fixtures.json), and [prefit configuration](../06_experiments/results/alfa_family_date_robustness_v0_1/config_before_fits.json).
