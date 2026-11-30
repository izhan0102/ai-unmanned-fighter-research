# Targeted validator blind-spot diagnostic

Date: 30 November 2026.

I first outlined five next steps, then prepared 20 white-box development source cases with 29 authored candidate responses. Fourteen cases have provisional contract interpretations and six boundary cases have no assigned expected output. I wrote cases/protocol before executing the unchanged validator; the dataset generator imports neither parser nor validator. I do not claim independent authorship.

The replay produces eight false agreements and eight false flags among the 23 provisionally labelled candidates, with one labelled candidate unresolved. Among six boundary candidates, four agree and two remain unresolved. These are constructed diagnostic counts, not model error rates. I inspected negation, compound-number, keyword-scope and excluded-site cases and documented exact unit arithmetic. Scientific notation and height conflict remained unresolved, contrary to any assumption that they necessarily yield false agreement.

I retained live parser/validator/scorer files unchanged and archived their byte-identical snapshots, source hashes, full per-case JSON and compact CSV. No model weights, prompts, reference labels, historical results or task contract were changed. No inference run occurred. The report script recomputes saved counts, checks source hashes, and generates a graph that I visually reviewed before publication. Fixes are deferred to a separately versioned implementation.
