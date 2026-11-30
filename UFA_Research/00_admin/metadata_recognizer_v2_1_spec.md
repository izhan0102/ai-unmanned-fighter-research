# v2.1 development correction before replay

Date: 30 November 2026. The v2.0 grammar and replay remain preserved. During review I identified an ambiguous combination not excluded by the initial directive parser: a negative prefix followed by `create no record`. For example, `Don't create no record` has double negation and cannot be assigned the ordinary single-prohibition interpretation without an additional policy.

v2.1 retains the v2.0 specification except that a negative-prefix directive must use `a` or `one`, and `create/make/prepare no record` must have no negative prefix. Combined forms return unresolved coverage. This is a development correction, not a newly evaluated language capability or an expert annotation. Two synthetic regression strings test the correction.

The complete 101-row saved-output replay is repeated in a new result directory without replacing the v2.0 run. All other data, reference labels, schema checks and evaluation measures remain unchanged. The correction is motivated by code review, not a selected gain on those 101 rows. I report whether replay counts change and retain the tests separately from model performance.
