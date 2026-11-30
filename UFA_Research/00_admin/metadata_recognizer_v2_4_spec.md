# v2.4 relational single-site constraints before replay

Date: 30 November 2026. This extension addresses a known development gap. It is not a new-model experiment, independent semantic review or claim of novelty. All earlier specifications and replays remain unchanged.

The record directive may explicitly state a single record or single-site record, including the token sequence `single-site`. This is record-field cardinality, not a claim about aircraft. A negative prefix combined with `no` remains outside coverage.

I add three compositional site-constraint productions: (1) a record `whose site must be [exactly] SITE and [exactly] SITE`; (2) `its sole site is required to be both SITE and SITE` following a record directive; and (3) `require SITE and SITE as incompatible values for that one site field` following a directive. Site values must come from the existing finite vocabulary. The relation is simultaneous requirements on one site field, not alternative choices or revision precedence. Extra unknown text is not ignored.

The productions share one list parser and retain source spans and required-site roles in the trace. Two or more required values are retained; distinct values produce the existing site_conflict clarification after ordinary field checks. Equal repeated values need not conflict. A literal assertion of incompatible values requires distinct values; claiming that equal values are incompatible is unresolved rather than accepted as a contradiction.

`Neither site replaces the other` may refer to an existing multi-value site requirement. Unlabelled `neither replaces/supersedes the other` or `no precedence` requires the last parsed field to be that multi-value site requirement. These clauses do not invent a requirement when no such relation has been parsed. Explicit `or`, revision instructions, negated require clauses and unrelated fields stay outside this extension.

Before replay I retain all 26 earlier checks and add tests for distinct/equal required values, changed sites/field order, alternatives and revisions, false incompatibility, unbound precedence, scope and complete source consumption. Replay the identical 101 saved/authored candidates in a fresh directory with all parent-source snapshots. Report coverage, wrong releases, correct withholding, loss/change of prior coverage and the handling of D006-V3. Its known status makes this a development repair, not unseen generalisation. No new inference, timing measurement or statistical claim is planned.
