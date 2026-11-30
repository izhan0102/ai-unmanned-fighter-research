# Targeted validator probes before fixes

Date: 30 November 2026. I inspect the frozen original `metadata_validation.py` and its bounded parser using hand-authored candidate outputs. This is a white-box development diagnostic after seeing source code, not a model experiment, random sample, adversarial attack benchmark or unseen test.

I save all cases, candidate outputs, intended meanings and scope distinctions before executing the probe runner. The authoring script does not import the parser or validator. Candidates deliberately include plausible wrong responses and correct responses. Their frequencies are constructed and must not be reported as model failure rates.

Fourteen source cases have provisional interpretations under the existing contract. Six instead expose an unspecified representation or response-policy boundary; I assign no forced expected JSON to those cases. A diagnostic intended number or lost sign is not a complete adjudicated task label. Boundary cases are excluded from reference-correctness totals and reported separately. All cases remain development material with no independent annotation.

For each labelled candidate, I report whether it agrees with the provisional reference and whether the original validator agrees, flags or leaves it unresolved. False agreement means a provisional-reference-incorrect candidate receives `agrees_with_baseline`. A correct candidate receiving a flag is a false flag under that provisional interpretation. Unresolved is a coverage outcome, not an incorrect response or successful interpretation. Candidate-level totals include multiple responses per instruction and are not independent scenario counts.

For boundary candidates I report the validator decision without assigning truth labels. In particular, agreement with a sign-stripped or suffix-extracted number demonstrates missing coverage checks, not a validated policy for negative values or new numeric syntax. I preserve controls for canonical inputs, wrong conversion, explicit ASCII negation, equivalent values and true contradiction.

I run no new model inference and change no parser, validator, task contract or historical results in this batch. Fixes require a new implementation version and declared scope. The original source bytes, input/candidate hashes and outputs are archived so later patches cannot replace this baseline evidence. This stage concerns fictional metadata interpretation only.
