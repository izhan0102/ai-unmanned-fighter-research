# Metadata recognizer v2.0: bounded development specification

Date: 30 November 2026. I define this version before implementation and replay. It is an engineering baseline informed by existing development cases and prior art, not a proven new method. Original files, task outputs and labels remain frozen. The recognizer supports a subset of the existing fictional record task; it does not extend the old response vocabulary.

## Declared input subset

The grammar starts with an optional `Do not export a PDF.` clause, followed by one record directive. Record verbs are create/make/prepare; determiners are a/one, or no for non-creation. The noun is `record` or `survey metadata record`. An optional `for SITE` can name ALPHA/BRAVO/CHARLIE, optionally followed by `, not SITE` to exclude a site. Directives can instead begin `Do not`, `Don't`, `Never`, or `Do not, under any circumstances,` for non-creation.

After a positive directive, labelled duration, height and site fields can occur in either order, separated by colon, comma, semicolon, period, `with` or `and`. Duration/height may use `requested`, `a`, `of`, `is`, or colon in their declared positions. Quantity lists can use `and` between explicitly supplied quantities; optional `exactly` qualifies a quantity. An explicit `neither replaces the other` clause is permitted only after a multi-value field. No revision or precedence inference is supported.

Units are seconds/secs/s/minutes/mins for duration and metres/meters/m/feet/foot/ft for height, including ordinary singular forms. References are AGL/MSL or the phrases above ground level/above mean sea level. One optional final `Do not use REF; use REF.` selects a height reference and excludes the other. It is supported only when a height field exists and the selection is internally consistent. This is not general discourse resolution.

A non-creation directive may end alone, or be followed by a single context clause of the form `SITE, TIME and HEIGHT REF are context only.` Context values never become an active record. Other context language is outside the grammar.

ASCII letters are case-insensitive. Curly apostrophes U+2018/U+2019 map to ASCII apostrophes one character at a time, preserving character offsets; other Unicode substitutions are not assumed. Whitespace is permitted. Supported punctuation is colon/comma/semicolon/period; hyphen is permitted only inside a spelled-out number. Every non-whitespace character must tokenize, and every token must be consumed by a grammar production. Unknown tokens/clauses, comments and unknown operations are not discarded.

Numbers are unsigned ASCII integers or decimals with digits before and after the point, or English integers from zero through 999 using ordinary tens/hundreds, optionally `and` after hundred and a hyphen between tens and ones. This version does not support signs, leading-dot decimals, scientific notation, thousands separators, thousands, fractions or hours. Unsupported number text must not be reduced to a recognised suffix. Positive quantities are required for a covered interpretation because the existing output checker requires them. Non-positive or unsupported values produce checker-level unresolved coverage, not a new task reason code.

## Meaning and abstention

Repeated quantities are compared using exact rational canonical values: 60 seconds/minute and 381/1250 metres/international foot. Equivalent values do not conflict. More than one selected site, a site both selected and excluded, or more than one distinct duration can use the existing site_conflict/duration_conflict reasons. Other incompatible references or height values are unresolved because their task reason codes are unspecified. No value is invented.

For otherwise compatible positive directives, exactly one missing site, missing duration unit or missing height reference can use the existing corresponding reason. Missing entire duration/height, missing height unit, multiple omissions and unsupported reasons remain unresolved. A fully complete compatible record produces the old record JSON. Output conversion to float occurs only at the boundary; trace arithmetic retains exact numerator/denominator values. The existing absolute output tolerance remains unchanged.

Successful recognition returns an interpretation and source spans for all consumed tokens, including syntax. Spans report raw character offsets and roles. This trace is diagnostic, not a proof that arbitrary English intent was captured. Syntax consumption and semantic coverage are distinct: an entirely consumed sentence can still lack a defined response policy.

The checker first applies the unchanged output contract. For a contract-valid candidate, it either compares with a covered recognizer interpretation, flags disagreement, or returns unresolved outside coverage. It never repairs, executes or replaces an output. Recognizer-only output is an essential baseline: on this covered subset the LLM may add no information.

## Development replay plan

Replay all 29 authored probe candidates, preserving the six unlabelled boundary cases outside correctness totals. Replay saved 0.6B and 4B JSON-only outputs on all original 36 examples each; do not generate new predictions. Compare schema-only checking, original parser agreement, v2 agreement and abstain-all. Report release coverage, wrong agreements, correct outputs withheld, unresolved counts and conditional error among released labelled outputs (undefined for zero releases).

Also report recognizer input coverage and reference agreement of recognizer-only output. Compare the old and new checker on the new recognizer's common covered subset, while reporting how many inputs that excludes. This is a common-subset diagnostic, not matched population coverage or unseen performance. No significance test or new latency claim is planned for these visible fixtures. Report regressions and reduced coverage even if false agreements improve. No success threshold is selected after observing the replay.
