# Decision usefulness replay

3 December 2026. Task 5 is a descriptive replay of inspected fixed-score bounds. Before aggregating this replay I fix its scope: all 12 session results, the equal-session macro result, and all 12 single-session-deletion macros. Deletions change evaluation weights only; no model is refitted. These 25 views are dependent summaries, not 25 independent experiments.

For AUC compare the existing ordered marginal outer range, unordered paired range and ordered paired range. For AP compare the existing ordered marginal outer range and ordered paired range. AP temporal-order increment remains outside this replay because no compatible unordered AP result is available. Use exact rational endpoints from saved per-session data. Never change scores, ambiguous rows, band widths, metrics or labels.

For a required metric improvement delta >= 0, U is strictly higher by more than delta only if the lower difference bound exceeds delta. W is higher only if the negative upper bound exceeds delta. Report zero-margin signs and the entire possible strict-margin frontier, rather than selecting a favorable operational threshold. A positive frontier f means all margins 0 <= delta < f are certified within the contract; equality is excluded. Exact ties have no strict positive frontier.

Report every session and deletion, containments, additions to sign decisions and intervals of margins where a tighter compatible bound adds an inference. Keep marginal-to-paired and unordered-to-ordered comparisons separate. Retain negative and unidentified outcomes. Plot the full-session decision counts and macro frontiers with units and scope labels.

This tests conditional decision relevance, not operational usefulness or novelty. No justified minimum effect, missed-fault cost, false-alarm budget or detection deadline is available; do not invent one or equate an AP/AUC gain to a flight benefit. Stop after this replay and interpret it with task 6's annotation evidence. Checks must reconstruct aggregation and signs independently of the reporting routine; no new detector tests or fits are needed.
