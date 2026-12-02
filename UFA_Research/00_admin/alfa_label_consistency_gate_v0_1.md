# Annotation consistency gate before a paired baseline

Date: 2 December 2026. Saved before inspecting annotation-value outcomes or fitting a model.

Inspect only the already acquired failure-status CSVs for the 47 exact processed folders. Verify their recorded source hashes. Record header fields, canonical integer receive times, row counts, first/last times, value tokens and generic positive/nonpositive counts. Accept the documented Bool/Int8 annotation representation as true/false or integer values; do not interpret actuator-state codes, construct faults or infer exporter intentions.

The proposed artifact-onset labels are internally consistent only if every annotation-bearing folder has nonempty, readable `%time` and `field.data` columns, nondecreasing receive times, a positive first value, and no later nonpositive value. A failure blocks the proposed classifier experiment pending a separately documented label-policy decision. Absence of annotations on the explicit unknown is not a healthy-state claim.

This gate checks consistency of the supplied labels, not independent physical truth. Keep the 0.2-second annotation-timing limitation described by the dataset authors explicit. A later offline baseline, if permitted by this gate, will exclude a conservative ±0.2-second band around the earliest annotation timestamp from known-labelled training and evaluation in both policy arms. Record this rule before seeing performance outcomes.
