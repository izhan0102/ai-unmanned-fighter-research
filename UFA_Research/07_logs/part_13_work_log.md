# Versioned checker implementation and development replay

Date: 30 November 2026.

I wrote a bounded recognizer specification before implementation, preserving the original task, parser, validator and results. The new recognizer consumes the entire input or abstains, keeps raw source spans and typed exact-rational quantities, handles specified negation/exclusion constructions and distinguishes syntax consumption from supported response policy. Ten v2.0 software checks passed before the saved-output replay.

The v2.0 replay covers 101 candidates: 23 provisionally labelled authored probes, six unlabelled boundary candidates, and 36 saved outputs from each JSON-only model configuration. No inference was rerun. Four baselines separate schema-only checks, original parser agreement, versioned recognition agreement and abstain-all. Source snapshots and pre-run hashes are retained.

Code review identified a double-negation combination. I specified a v2.1 correction, preserved v2.0 files/results, created a separate version and added a regression check. The expanded eleven-check suite passed. Repeating the 101-candidate replay in a new directory leaves all pool counts unchanged. Neither suite is independent semantic validation.

On labelled probes, wrong agreements fall from eight to zero with the same 12/23 observed releases; correct candidates withheld fall from nine to one. However, only 11/36 original instructions are in the new grammar. The new checker withholds four smaller-model correct responses and 24 larger-model correct responses. I record this coverage regression as a major unresolved weakness, not an overall improvement. The common-covered original subset shows no release/error advantage over the old checker.

I generated the report/graph from saved counts, verified source hashes and preserved per-case unsupported reasons. The graph was visually reviewed. No novelty proof, independent review, unseen evaluation or aircraft capability was established. Further grammar development must remain separate from claims of generalisation.
