# Semantic review and pilot construction log

Date: 30 November 2026.

I searched primary research on semantic parsing robustness, paraphrastic consistency, ambiguity resolution and metamorphic testing. I archived P14-P17, extracted all pages, inspected title-page renders and read selected passages. I did not reproduce their findings or complete full methods reviews of P16/P17. Bibliographic and acquisition records retain exact source URLs and hashes.

I constructed development-only survey-metadata fixtures and their explicit task contract. The fixtures are fictional authored examples rather than measured data. I separated visible inputs from provisional answers and logged the absence of independent annotation. No expert annotation, human-participant study or local-model evaluation occurred.

I built and ran mechanical validation over 36 rows in 12 clusters and two changed-meaning controls. The report is in part_05_pilot_validation.json. I added failure-injection checks covering duplicate IDs, input/answer leakage, incorrect conversion, collapsed height-reference distinctions and accidental test-split relabelling. These checks validate data plumbing, not model quality or annotation correctness.

All six integrity tests passed. I exclude transient interpreter caches from the research manifest and Git repository; they are not research results. Original papers and constructed artifacts remain included.

I retained original-source attribution and earlier records. I have not established novelty; a bounded parser baseline and an assessment of the task's research value are still required. Simulator construction remains deferred.
