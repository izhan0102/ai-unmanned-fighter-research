# Literature follow up and contribution priority

4 December 2026. I followed the two original access gaps through publisher, author and public repository routes. Neither full target paper was retrieved. I also completed one additional primary reading and identified a new potentially close preprint. The novelty claim remains unsupported; the completed model experiments and their negative findings are unchanged.

## Original access gaps

The CIKM 2006 article P52 remains unread in full. Its publisher PDF returns HTTP 403 through an ordinary Windows HTTPS request. Two author-hosted pages were retrieved successfully. Their relevant entries link to the publisher and bibliographic metadata, but do not provide a PDF for this article. A discovered university-hosted mirror failed transport; this does not establish that the paper is unavailable everywhere.

The NIST `inferredAP.pdf` download is four pages and has SHA256 `5e4021aa583e6f791c36105e767b24d4648c7b19260ae2e240a67b1ef3d5aafe`, exactly matching P55's previously reviewed technical note. It is another host for the same bytes, not the ten-page CIKM article, an additional distinct reviewed work or closure of P52. The [publisher record](https://doi.org/10.1145/1183614.1183633), [author bibliography](https://www.khoury.northeastern.edu/home/jaa/papers/chron.html) and [NIST mirror](https://trec.nist.gov/data/terabyte/06/inferredAP.pdf) identify the respective records.

S42, [Bag Design for Model Evaluation from Aggregate Labels](https://openreview.net/forum?id=R5trgSDrJp), still presents a browser verification page; the ordinary PDF request returns HTTP 403. A secondary site reproduces discussion attributed to reviewers and authors, but I do not treat that reproduction as verified primary methods or close the gap. No challenge was bypassed, account used, message sent or paid access purchased.

## Additional primary reading

P58 is Kim and colleagues, [Towards a Rigorous Evaluation of Time-Series Anomaly Detection](https://doi.org/10.1609/aaai.v36i7.20680), AAAI 2022, pages 7194–7201. I read all eight main-paper pages and inspected complete PDF pages 3 and 4, covering its scoring definitions, baseline and proposed evaluation rule. Appendix material mentioned by the paper was not acquired, and its experiments and proofs were not independently reproduced.

The paper shows that point adjustment can inflate thresholded F1 and compares learned detectors with untrained or input-magnitude baselines. It proposes PA%K and discusses incomplete labels and threshold selection. Our studies instead keep ordinary ranking metrics and examine training-label assumptions, common-label onset ranges and recording groups. Thus the warning that evaluation choices can mislead is already established, while this reading alone does not settle priority for our specific empirical result. Its protocol is not substituted into the completed studies. The local source and review hashes are recorded in the reading supplement.

## Newly identified close lead

P59 is Tabasi and Gupta, [Contaminated by Construction: Training Contamination and Sampling Granularity Decide Which Anomaly Detector Wins](https://ssrn.com/abstract=7415960). The primary indexed SSRN record lists an 18-page preprint, written 31 August and posted 11 September 2026. Its abstract reports contamination-related ranking changes and a study varying contamination, sampling and device shift. The direct download returns HTTP 403. I have not read its methods, checked its results or verified its claimed guarantees. This is an additional priority lead, not evidence of either equivalence or novelty.

The two original leads and P59 therefore remain unresolved. A related journal extension with DOI `10.1007/s10115-007-0101-7` was encountered as a publisher preview only; it is not substituted for P52 or counted as a reviewed work.

## Decision and compilation update

The [version 0.2 literature addendum](../09_compilation/v0_2/literature_addendum.md) adds this reading and the open preprint to the version 0.1 evidence outline. The original source register and compilation snapshot are preserved because their hashes are part of the earlier provenance chain. New source records appear in a separate supplement.

I retain the no-go decision for a novel-method claim and do not claim first-in-literature empirical priority. Seven primary methodological works are now read at the recorded scope: the earlier six plus P58. A further public mirror does not increase that count. The result-specific calculations remain valid at their stated scope, but a generic evaluation warning or negative experiment is insufficient to establish novelty.

For further access work, the precise missing inputs are P52's ten-page article, S42's primary paper and revisions, and P59's 18-page preprint. Another access attempt should depend on a new permitted public location or a user-supplied lawful copy. Repeating the same blocked URLs or silently replacing the target with a related note will not improve the comparison. Until those methods can be assessed, the bounded empirical outline can be maintained, but a novelty-led manuscript should not be promoted as ready.
