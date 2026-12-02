# Part 70: a specific evaluation-method candidate

2 December 2026. I started a new technical question instead of extending the closed classifier-sweep branch: **Can I compute exact, attainable bounds on a paired ROC-AUC comparison when each sequence's anomaly onset lies somewhere in an allowed time band?**

The contribution candidate is the combination of a shared label assignment, ordered single-transition ambiguity, a variable positive count and attaining witnesses. AUC rank identities, dynamic programming and the principle of preserving common labels are established mathematical tools. I do not claim those ingredients as inventions. This is a possible evaluation-method contribution, not a new flight detector or a solution to fighter development.

## What the literature search does and does not show

[P48, Sørbø and Ruocco](https://doi.org/10.1007/s10618-023-00988-8) surveys anomaly-evaluation metrics and discusses temporal tolerance and label imprecision. I reviewed relevant publisher passages through the web tool; the attempted local HTML download returned a Client Challenge page, preserved as such. The correction log explicitly distinguishes visible primary web reading from the unavailable local article text. I did not reproduce any surveyed metric or infer the absence of exact-bound methods from this survey.

[P49, Scharwächter and Müller](https://arxiv.org/abs/2008.05788v1) studies temporal-tolerance precision/recall and their statistical interpretation. I screened its primary abstract only. It is evidence that temporal-tolerance evaluation is established, not an exhaustive comparison against our proposed optimisation problem.

A potentially very close lead, *Bag Design for Model Evaluation from Aggregate Labels*, was found through an index. Its primary OpenReview forum/PDF presented a verification challenge, and its public API request returned HTTP 403. I did not bypass those restrictions. Its full primary methods were not acquired, so I cannot assert a verified technical distinction or claim priority over it. I retain this as an unresolved novelty risk rather than relying on the index as technical evidence. The [access/search record](../07_logs/part_70_prior_art_scope.json) and [local-content correction](../07_logs/part_70_primary_access_correction.json) preserve that limitation.

The exact setting worth comparing is: finite realised binary labels; one allowed transition per disjoint ordered band; no known fixed global positive count; two fixed score vectors evaluated against the same unknown labels; sharp comparison endpoints rather than a probability estimate or tolerance-adjusted score. This defines a concrete research question. It does not, by itself, prove that no previous paper solves it.

I proceeded because this question admits a proof, executable solver, exhaustive falsification checks and a concrete comparison where preserving shared labels can matter. The [protocol](../00_admin/paired_onset_auc_protocol_v0_1.md) predates the new bound outputs. The original corpus/model outcomes were already inspected, so the empirical application remains adaptive development.
