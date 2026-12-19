# Evidence and Uncertainty in AI-Controlled Uncrewed Aircraft
## An Empirical Analysis of Public Flight Reports

Muhammad Izhan · Independent researcher · Bengaluru, India · 19 December 2026

[Read the revised manuscript](Preprint.pdf) · [Download source and results](Study-v2.zip) · [Review materials only](Review-v2.zip)

[IEEE](IEEE.pdf) · [ACM](ACM.pdf) · [Springer LNCS](Springer.pdf) · [Elsevier](Elsevier.pdf) · [Anonymous manuscript](Anonymous.pdf)

## Main finding

Of 23 selected releases, seven quantify an individual test duration. Two others report an approximate single-flight AI duration or a lower bound associated with a series. None pairs precise active and total time for the same flight. A reader who combines partial disclosures without matching aircraft, functions and intervals can calculate an unsupported fraction. The text uses three overlapping X-62A accounts to demonstrate the problem.

The study is retrospective. The unit is the public account, not an independent flight or a country's capability. There is no first-in-literature claim. The bounds follow from elementary set arithmetic. New material includes the expanded coding, counterexamples, campaign comparison, joint exposure check and reviewer materials. This version supersedes the [nine-report draft](../aircraft_v1/README.md). The [previous UAV analysis](../paper_v1/README.md) overlaps with the supporting section. Disclose that reuse when submitting. Do not treat the versions as independent publications.

## Study files

- [Report register](reports.json) gives one row per source, exact URL, issuer, coding, time qualifiers and reasons. Null duration means no qualifying number. The country field is contextual, sometimes the release location, not necessarily aircraft origin or test site.
- [Search log](search.json) lists the 19-query extension, exclusions and additional discovery and verification searches. This is not a systematic review. It cannot reconstruct the full search universe or first study screening denominator.
- [Reference checks](references.json) include all 22 previous references, 14 new primary accounts and the ALFUS framework. Four contextual works were retired from the paper. The report titles and dates identify the releases, not necessarily the date of flight. Original issuer wording is authoritative. The abbreviated citations omit some subtitles and trademarks. Some direct requests failed. Indexed issuer passages, local primary materials from earlier rounds and metadata were checked at the levels specified. No claim of full independent verification.
- [Numerical results](results.json) and [joint exposure checks](overlap_checks.json) reproduce the counts and interval arithmetic. The 310 minutes in the first edition were an upper ceiling for two selected reports only. Version 2 recomputes the corresponding sum across four qualifying reports. Neither represents hours logged by a single AI.
- [Reproduction notes](reproduction.md) give the earlier data sources, assumptions and commands.

## Open items

No second reviewer has submitted a classification. Send only the two files in the review ZIP to an independent reviewer before sharing any results. Publication of this project makes perfect blinding impossible. The [protocol](review_protocol.md) explains how to compute agreement afterwards. No one was contacted. No Zenodo deposit or DOI has been created for this project. A public versioned Git commit is available. The research affiliation remains independent. No claims of publisher acceptance, venue compliance or institutional sponsorship are made.
