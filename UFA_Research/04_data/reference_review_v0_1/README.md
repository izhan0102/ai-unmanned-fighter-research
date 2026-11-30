# Human reference-review packet

Status: prepared, not reviewed. I have not obtained independent annotations.

I share only this folder with a reviewer, preferably a classmate or lecturer who understands JSON and basic unit conversion and has not read the reference labels or model outputs. The full public repository contains answers and a source-ID mapping, so it is not a controlled blinded environment. Shuffling reduces grouping cues; it does not guarantee blinding or statistical independence. Reviewing these civil paperwork examples does not require aircraft design expertise.

## Reviewer instructions

1. Read `task_contract.md`. Interpret each instruction using only that contract. Do not consult the existing references, model responses, parser or answer-generating software. A calculator is permitted; record any other assistance in the declaration.
2. Work in a copy of `review_form.csv`. Preserve the `review_id` and `instruction` columns. Set `judgement` to `answerable`, `ambiguous` or `contract_defect` for every row.
3. For `answerable`, enter the complete proposed output JSON in `expected_json` and explain your reasoning in `rationale`. This includes cases whose correct response is clarification, non-creation or out-of-scope. An instruction requiring clarification is still answerable under a clear contract.
4. Use `ambiguous` if the contract cannot determine a unique response, or `contract_defect` if the response specification is inadequate. Leave `expected_json` blank and explain the issue. Do not invent a missing default to complete the form.
5. Complete `reviewer_declaration.json` using a pseudonymous reviewer code, ISO review date, honest exposure/assistance declarations, and a short independence description. Set `review_status` to `complete` only after finishing all rows. Avoid personal contact details in files intended for public GitHub.

CSV editors must preserve quoted JSON and commas. A UTF-8 text editor or spreadsheet application is suitable. The untouched blank packet is retained as evidence of preparation, not reviewer work. Returned forms should receive a new directory/version; do not overwrite the blank packet or the historical references.

## After a review is returned

I run `python UFA_Research/00_admin/validate_reference_review.py PATH_TO_RETURNED_FOLDER` from the repository root. Passing checks means structurally complete, not correct or independently verified. Exposure and assistance declarations require judgement; software cannot certify them.

I then compare each proposed answer to the original provisional label and discuss disagreements without treating either answer as automatically correct. I record initial answers, rationale, disagreement category, decision and supporting contract clause. Unresolved items remain flagged. Any changed contract or labels receive a new version. Historical pilot scores stay frozen; rescoring receives a separate label-version identifier.

One reviewer comparison supports a description of agreement with that reviewer. It does not justify claims of expert consensus, inter-rater reliability among a population, or operational validation. If no reviewer is available, I retain provisional labels and limit the project to exploratory development results.
