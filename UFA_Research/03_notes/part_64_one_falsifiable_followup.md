# Part 64: one control rather than another general audit

2 December 2026. I designed a single bounded follow-up in [the fixed protocol](../00_admin/alfa_class_mass_control_protocol_v0_1.md). It is design only. It will compare quarantined training, inclusion under assumed-zero labels and class-mass-matched reweighting. All arms will share preprocessing fitted only on quarantined training.

That common preprocessing is deliberately different from the earlier experiment, where each arm fitted its own statistics. Consequently the old fitted parameters cannot be reused as these new results. The plan uses one standard ridge family, fixed penalty one, the existing 12 holdouts and 36 planned fits. There is no family search, tuning budget, added LLM or new data acquisition.

The primary contrast is inclusion AP minus weighted-control AP within each original session. All 12 effects and influence diagnostics must be shown. If matching class mass removes the apparent favourable effect, or its sign depends strongly on one session, I must reject a robust recording-specific benefit. If a difference persists, it remains conditional on this control and this corpus; it does not certify labels or establish a new algorithm.

This is a stronger explanatory diagnostic than repeating the old inclusion/quarantine comparison. It is not an external confirmation because the corpus and related outcomes are already inspected. It is not a substitute for a novel technical idea, and the use of a conventional control is not itself claimed as new.

I will stop after interpreting that defined comparison rather than keep adding audit batches or stronger models to imply originality. An uninformative or negative finding stays in the record. If no clear empirical contribution remains after comparison with closest work, this branch should be retained as a reproducibility exercise and the main research question reconsidered.
