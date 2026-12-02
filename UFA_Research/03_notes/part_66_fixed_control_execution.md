# Part 66: executing the fixed class-mass control

2 December 2026. I executed the already specified [three-arm protocol](../00_admin/alfa_class_mass_control_protocol_v0_1.md), without adding a model family, changing the penalty, acquiring new data or tuning against its outcomes. The original design-only protocol is preserved; this note records its execution status.

I fitted 36 study models: 12 filename-session holdouts times three arms. Q quarantines the explicitly unlabelled sequence; U includes it with its released zero-label assumption; W uses only the labelled training rows but increases source-zero weights to match U's positive and negative training mass. The 46,967 labelled evaluation rows are identical across arms. The unknown sequence's 2,054 rows are never evaluated.

For every holdout, medians, means and scales are fitted only on Q's training rows and then held exactly equal across all three arms. Thus this diagnostic controls preprocessing as well as matching class mass in U versus W. Its inclusion scores differ from the earlier experiment, which fitted preprocessing separately for each arm. I do not silently replace that earlier result.

The standard weighted ridge objective and unpenalised intercept are as frozen in the protocol. Five tiny fixture fits passed before the study: four use the weighted solver and one is a legacy-ridge reference. They check the hand-derived intercept, unit-weight equivalence and invariance to scaling all observation weights. These are separate from the 36 scientific fits.

Code/input/protocol/fixture hashes were written before the first study fit. All 36 fits completed without solver failure. Model parameters, exact membership records, row-index hashes, weights, prediction scores and ranking metrics are saved under [the result directory](../06_experiments/results/alfa_class_mass_control_v0_1/result.json). No LLM weights changed, no new weights were downloaded, and no operational flight or combat system was implemented.

This is an adaptive same-corpus diagnostic: the dataset and related outcomes had already been inspected. Filename keys are grouping proxies, not certified independent physical flights. The source preprocessing remains retrospective, including within-sequence filling, so these results do not establish real-time detection.
