# Separate JSON-only development condition

Date: 30 November 2026.

I checked the pinned llama.cpp server documentation for `response_format` support and saved a follow-up protocol before starting inference. This is a development follow-up informed by Part 6, not an independent preregistration. The plain JSON-object option constrains syntax without supplying a task schema or reference answers.

I created a separate runner from the original implementation, retaining the original runner and evidence bytes. I changed the output directory and recorded condition metadata; the measured request adds only `response_format: {"type": "json_object"}`. The unrelated warmup stays the same. The runner saves the new protocol/input/code hashes and configuration before inference and opens reference labels only after response generation. No repair, retry, prompt rewrite or reference-dependent decoding is used.

The comparison script recalculates primary scores, checks recorded source hashes and pre-run configuration, distinguishes strict JSON-object parsing from full contract validation, and retains paired case transitions. It generates a separate graph and first-person results note from saved measurements. It does not change earlier reports or results.

The reference labels still need independent human review. Another review by the same research assistant would not establish independence. The constructed cases remain development data; the present experiment does not establish a research contribution or resolve an aircraft-development limitation.

The run completed all 36 requests without runtime/missing failures or truncation. All 36 outputs parse as JSON objects; 28 meet the task output contract and 13 fully agree with provisional references. Paired checks show the same 13 passing cases as the old fence-removal diagnostic, with no newly passing or regressing cases by that measure. Median local response time was 7.787 seconds. I checked source/configuration hashes, recomputed scores and retained raw outputs and the server log. The earlier evidence checks still pass. I visually reviewed the separate comparison graph before publication.
