# Closest methods for evaluation with uncertain labels

3 December 2026. Task 2 reviews a bounded core of six primary works: seven PDFs including one supplement, with all 60 pages of available text read. Ten complete pages containing important equations, annotation models or protocols were rendered and inspected. This is a methodological reading, not a reproduction of the authors' code, experiments or proofs. The full-text review is complete for this core; two named close leads remain inaccessible or unreviewed, so the broader literature clearance is incomplete.

The core was selected for direct relevance to shared-label AUC comparisons, paired AP, incomplete assessments, temporal tolerance and uncertain timestamps. It includes references discovered within the papers. This is a targeted review, not a systematic search of every database. [The inventory](../04_data/closest_methods_review_v0_1/reading_inventory.json) records exact versions, hashes, page coverage, access outcomes and local reading materials.

## Paired AUC and selective verification

**P54. Peida Li, Certifying Remaining AUC with Selective Verification, arXiv:2612.01729v1.** Submitted 1 December 2026; the PDF front page says 2 December. This is a preprint. [Primary version](https://arxiv.org/abs/2612.01729v1).

All 22 pages were read. Section 3, Equation 5 and Appendix D are the closest passages. The paper projects a shared outcome region onto AUC contrasts. Appendix D explicitly obtains exact fixed-total paired AUC endpoints by sorting differences of midranks, including ties. Its main target is remaining achievable AUC, with verification-design confidence guarantees under stated assumptions. It also studies fixed-score contrasts and reports limitations of finite-state information and generalization.

Our unordered baseline uses the same rank-difference principle after conditioning on positive count. Our ordered solver adds suffix constraints and searches possible counts. Those differences do not establish originality. The broad ideas of common-completion AUC bounds and tighter direct contrasts already have explicit primary support. The paper's sampling guarantees cannot be attached to our hypothetical onset bands.

## Paired AP with unjudged documents

**P57. Ben Carterette, James Allan and Ramesh Sitaraman, Minimal Test Collections for Retrieval Evaluation, SIGIR 2006.** [Primary university copy](https://ciir.cs.umass.edu/pubfiles/ir-475.pdf).

All eight pages, including the appendix, were read. Section 3 on PDF page 2 writes AP and the difference between two systems as quadratic expressions in common binary relevance labels. Equation 3 supplies a sufficient worst-case sign condition. The paper then uses a probabilistic comparison with assumed relevance probabilities and a normal approximation to guide judging; its implementation truncates retrieved lists.

This directly precedes our basic quadratic AP representation and the objective of deciding a winner under incomplete labels. Our implementation instead enumerates exact extrema over ordered onset choices, with variable positive count and tie-block AP. Those are specific computational choices, not evidence that quadratic paired AP is new. The paper's sufficient condition is not presented here as a sharp solver for our feasible set, and its probability-based conclusions are not transferred to dependent UAV time series.

## Performance bounds and targeted judging

**P53. Alistair Moffat, William Webber and Justin Zobel, Strategic System Comparisons via Targeted Relevance Judgments, SIGIR 2007.** [Primary author copy](https://www.codalism.com/research/papers/mwz07_sigir.pdf).

All eight pages were read. Sections 2–5 develop rank-biased precision, residual uncertainty from unjudged documents, static and adaptive judging, and cautious system comparisons. The residual supplies a bounded contribution from remaining unknown relevance. The paper distinguishes measured lower values from upper and projected values when comparing systems.

It establishes prior work on reducing evaluation uncertainty to distinguish systems, rather than merely obtaining precise individual scores. Its metric and user-persistence interpretation differ from AP and AUC. Its discussion of MAP under incomplete assessment must not be misread as proving that finite constrained AP endpoints cannot be computed. I do not adopt rank-biased precision for aircraft monitoring without a task-specific justification. The author copy explicitly prohibits redistribution; it remains local and ignored.

## AP estimation from sampled assessments

**P55. Emine Yilmaz and Javed A. Aslam, Inferred AP: Estimating Average Precision with Incomplete Judgments, technical note.** [Primary university-hosted copy](https://www.khoury.northeastern.edu/~vip/study/sampling_files/Jay.Emine_inferredAP.pdf). This is a separate four-page document; it is not silently substituted for the ten-page CIKM article P52.

All four pages were read. Section 2 derives an AP estimator using sampled relevance judgments and known pool membership. The construction accounts for judged relevance above a retrieved item and uses smoothing when no judgments are available there. The evaluation samples a pool and compares inferred AP with bpref and complete-judgment AP.

This confirms substantial existing work on evaluating rankings with incomplete labels. It estimates performance under a sampling setup rather than computing a sharp range over monotone fault-onset assignments. Our ambiguous boundary rows are not a documented random sample from a relevance pool, so its estimator is not an interchangeable baseline under our current contract. A fair implementation comparison would first require a shared target and compatible assumptions.

## Temporal tolerance in anomaly evaluation

**P49. Erik Scharwächter and Emmanuel Müller, Statistical Evaluation of Anomaly Detectors for Sequences, arXiv:2008.05788v1, MiLeTS 2020.** [Primary version](https://arxiv.org/abs/2008.05788v1).

All five pages were read, upgrading the previous abstract-only review. Equations 2–3 and Tables 1–2 distinguish tolerating timing discrepancies in actual events from tolerating them in predictions. Section 3 uses permuted event sequences to examine how tolerance can inflate apparent precision and recall and to estimate null behavior.

The uncertainty is treated through tolerant scoring and a statistical null analysis. Our approach keeps ordinary ranking metrics and varies feasible labels. These answer different questions. Neither should be presented as universally superior without a common task. The permutation setup does not justify significance tests for our persistent fault labels or dependence structure. This work already addresses the general concern that forgiving timing discrepancies can change evaluation; that concern is not a new discovery of our study.

## Learning from uncertain timestamps

**P56. Roy J. Adams and Benjamin M. Marlin, Learning Time Series Detection Models from Temporally Imprecise Labels, AISTATS 2017, PMLR 54, pages 157–165.** [Primary paper and supplement](https://proceedings.mlr.press/v54/adams17a.html).

All nine main-paper pages and four supplementary pages were read. Section 3 models latent instance labels, observation counts and timestamp noise. It learns by marginal likelihood using dynamic-programming inference. The general inference cost is stated as O(L M squared), reduced to O(L M) for the experimental binary-count model. Section 4 and the supplement describe hand-aligned event labels and timing-noise evidence in mobile-health data.

This establishes prior probabilistic treatment of imprecise event times and ordered latent assignments. It trains a detector; our models stay frozen while evaluation labels vary. Its Gaussian timing model and measured mobile-health deviations cannot calibrate UAV onset bands. Learning a timestamp-noise distribution or using a dynamic program is therefore insufficient as a general novelty claim. Transferring the approach would require suitable event annotations and a separate training study.

## Access gaps and rejected material

**S42, Bag Design for Model Evaluation from Aggregate Labels.** The [primary forum](https://openreview.net/forum?id=R5trgSDrJp) and PDF again return a browser-verification page. The primary methods remain unreviewed. Secondary descriptions are discovery leads only; they do not verify equivalence, distinction or priority. No access challenge was bypassed.

**P52, the CIKM 2006 article.** The [publisher PDF](https://dl.acm.org/doi/pdf/10.1145/1183614.1183633) returns HTTP 403 through a normal request with default Windows TLS validation. Publisher metadata and the separate P55 note do not amount to reading the full article.

An older NIST reference points to `ceas.cc/2006/26.pdf`. That URL now returns a different ten-page paper, *An Exploratory Study of the W3C Mailing List Test Collection for Retrieval of Emails with Pro/Con Arguments*. Its first page was checked, and it was rejected as the intended AP source. The response and hash remain recorded locally; it is excluded from the reviewed-page count.

## Consequence for this research

I withdraw any interpretation that the common-label AUC rank contrast or the basic paired AP quadratic expression is our invention. Previous implementation checks still establish computational correctness, not originality. Earlier broad candidate descriptions are superseded by this assessment.

The remaining question is whether a precisely defined onset-constrained analysis adds a useful, distinct result beyond the reviewed methods. This review does not establish that distinction, and the unresolved leads prevent literature clearance. The next planned task is the explicit comparison table. The current study specification and original experiment results remain unchanged; no new detector is fitted and no autonomous aircraft capability is claimed.
