# Context-v3 specification clarification

Date: 1 December 2026. Added after the frozen evaluation; does not change frozen code, protocol, fixtures or scores.

The frozen specification retains v2.4's whole-input route. Its sentence about non-positive quantities remaining unresolved must be read with that inherited polarity policy: a complete explicit prohibition can return `no_record` even if its contextual duration is zero. That outcome means do not create a record, not that the mentioned values are valid. A corresponding positive creation request is unresolved because its quantities are invalid. Contextual quantities parsed by the new role-clause validator require positive values and explicit units.

This distinction is recorded in a separate post-hoc development replay. The positive/negative zero-duration probes are not additional frozen-evaluation successes and do not change the 264/216 counts. No-record, covered, unit-consistent and physically feasible remain different predicates. No physical quantity validation should be inferred merely from non-creation.

This corrects the scope of the specification's broad wording, rather than silently modifying a source-hashed specification or inventing a stronger code guarantee. Future specifications should state this polarity precedence explicitly.
