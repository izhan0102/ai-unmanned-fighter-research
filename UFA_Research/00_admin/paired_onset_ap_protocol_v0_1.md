# Exact paired AP under onset uncertainty: development protocol

Date: 2026-12-02. This is an adaptive extension on already inspected ALFA scores, not a new held-out study. Before computing AP bounds I fix the following choices.

I reuse the frozen U/W score export and identical 36 ordered four-row onset bands from paired_onset_auc_bounds_v0_1. Unknown-label rows remain excluded. Labels outside those bands remain fixed. Each band permits a zero prefix followed by a positive suffix. The +/-0.2 second band is a hypothetical sensitivity contract, not calibrated physical ground truth. No model fitting, tuning or band widening is permitted.

The metric is non-interpolated, tie-block average precision: sum over descending-score blocks of block positives times cumulative precision, divided by total positives. I compute sharp common-label U-minus-W extrema, and separate marginal AP extrema as an outer comparison. Equal-session macro endpoints are averages of session endpoints because the feasible set is a product across sessions. These are deterministic ranges, not confidence intervals.

AP numerator is quadratic in binary labels. I will enumerate the complete product of suffix choices using an exact integer quadratic representation and retain attaining witnesses. This is exponential in the number of bands; a hard assignment cap must reject oversized cases. I do not claim a polynomial AP algorithm or novelty of enumeration or quadratic expansion.

Validation precedes real outcomes: deterministic small tied and untied fixtures, independent direct rational AP enumeration, all three bound modes, endpoint attainment, and rejection of invalid contracts. Real endpoint witnesses must be independently evaluated using the direct AP definition. Report wall time and input/code hashes. A complete independently implemented real exhaustive check is desirable and must be distinguished from witness-only checking.

Novelty gate: prior information-retrieval literature already studies AP under incomplete/imperfect judgments; general uncertainty-aware AP is not new. Exact-method priority and substantive empirical utility remain unresolved. Negative findings must be retained. Automated assistance is used for derivation, implementation and checks; no independent human replication is claimed.
