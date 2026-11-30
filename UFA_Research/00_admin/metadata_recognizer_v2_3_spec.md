# v2.3 explicit value-to-field bindings before replay

Date: 30 November 2026. This is another development extension, not an independently tested method. v2.2 and its measurements remain unchanged.

I add one record heading: `For the/a/one [new] survey metadata record, use ...`. Its body is a nonempty list of explicit bindings, separated by comma, comma-and or and, with an optional final period. The entire body must be consumed. Named-site headings and arbitrary commentary are outside this extension.

Binding forms are (1) an explicitly labelled site/duration/height field with one value, (2) `SITE as [the] site`, or (3) `QUANTITY as [the] [requested] duration/height`. Labelled duration/height can include `a/the`, `requested` and `of/is/colon`. Each list item binds one value; another value requires another item. The number/unit/reference primitives remain unchanged.

Quantity-first bindings must contain a recognised unit. The unit determines its dimension, and the explicit role following `as` must match it. Feet/metres cannot bind duration; seconds/minutes cannot bind height. A site cannot bind a numeric field. A recognised quantity is appended only after its explicit role checks. Units are not inferred from the output candidate. Missing/incompatible fields retain the old semantic coverage rules.

The new form composes field roles and list order rather than looking up an example ID or expected output. Equivalent values in repeated bindings are compared exactly; conflicting supported durations/sites retain their existing clarification meanings. Unknown fields, extra commands and trailing text abstain instead of being discarded.

Before the identical 101-row replay, the expanded software suite must exercise changed field order and values, mixed labelled/value-first items, wrong-dimensional roles, site/numeric confusion, trailing text, conflicting repeated bindings and raw-span integrity. All v2.2 checks remain in the new suite. No new inference, latency experiment, significance calculation or unseen-test claim is planned. Report any loss of prior coverage or changed interpretation, not just gains.
