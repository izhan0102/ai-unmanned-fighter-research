# Part 79: AP prior art and contribution decision

I do not treat an implementation that I derived as proof of priority. Evaluation with incomplete or uncertain labels has a substantial information-retrieval history.

The primary NIST TRECVID 2006 page describes inferred AP and its use with sampled judgments. It reports tests on TRECVID 2005 and points to Yilmaz and Aslam's work. This is an estimator under sampled judgments, rather than proof of equivalence to this finite onset-constrained bound solver. The ACM publisher record confirms the 2006 paper's title, authors, venue and DOI. I reviewed the NIST page and publisher metadata; I do not claim a full review of the ACM paper. An additional targeted web search located Moffat, Webber and Zobel's *Strategic System Comparisons via Targeted Relevance Judgments*; its full technical comparison is deferred. Search results and titles alone do not establish a methodological distinction.

Primary references:

- NIST, *Inferred Average Precision and TRECVID 2006*: https://www-nlpir.nist.gov/projects/tv2006/infAP.html
- Yilmaz and Aslam, *Estimating average precision with incomplete and imperfect judgments*, CIKM 2006, pp. 102-111: https://doi.org/10.1145/1183614.1183633
- Unreviewed full-method lead, Moffat et al.: https://www.codalism.com/research/papers/mwz07_sigir.pdf

Prior Part 75 also reviewed selected uncertainty-aware ROC/PR methodology in a primary dissertation. The unresolved aggregate-label model-comparison lead in S42 remains unresolved. I cannot claim to have ruled out close prior art for either paired metric.

## Decision

The AP calculation is a verified technical extension and gives a meaningful bounded negative finding: the observed group-deletion reversal persists across every allowed onset assignment. I retain it for a possible evaluation/sensitivity study. I do **not** promote exact enumeration, quadratic AP algebra, shared labels or general uncertainty-aware evaluation as a newly discovered method. The current record still lacks established methodological novelty and external predictive validation.

The next research decision should test a concrete unanswered question against accessible closest primary methods and genuinely separate observations, with a new frozen design. Merely adding metrics, model sweeps, plots or more same-corpus bounds will not satisfy the novelty goal. Larger hypothetical onset bands should not be selected after seeing outcomes to manufacture an effect. Any external predictive experiment must first resolve its source population and annotation semantics. The paper scope must remain a study of offline unarmed UAV fault-monitoring evaluation unless separate evidence justifies another scope.

No claim of fighter construction, autonomous targeting, improved flight control, universal model benefit or guaranteed publication is supported by these results.
