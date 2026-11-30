# Compositional coverage recovery

Date: 30 November 2026.

I first summarised the literature/archive, local-model development runs and validator findings. I inspected the exact v2.1 coverage reasons and wrote a v2.2 specification before implementation or replay. The extension composes labelled clauses around a single directive/heading, validates missing-information assertions against all fields, and verifies equivalence explanations arithmetically. It does not inspect case IDs or discard unknown clauses.

The new module inherits unchanged token/quantity primitives from the frozen v2.1 module. Nineteen regression checks pass: eleven retained checks and eight new checks for reordered clauses, headings, explicit omissions, contradictory/forward-referenced assertions, false equivalence, repeated/missing directives, field-specific pronouns and raw-span/unknown-clause behaviour. This is development testing, not independent validation.

The fixed 101-candidate replay uses saved model outputs and authored probes; no model inference is rerun. Original input coverage rises from 11/36 to 21/36; labelled probe coverage rises from 13/14 to 14/14. Correct outputs withheld fall from 24 to 14 for the 4B pool and four to two for the 0.6B pool; all correct labelled probe candidates are released. There are no observed wrong releases in these labelled replay pools and all six unlabelled boundaries remain unresolved. These facts do not establish population risk or a novel method.

No prior covered row is lost and no common-covered interpretation changes on this replay. Fifteen original inputs remain unsupported; I preserve their text and reasons in a dedicated CSV rather than imply the coverage problem is solved. Source hashes, parent dependency snapshots and both versions' metrics are verified; the generated graph is visually reviewed. Historical results remain unchanged.
