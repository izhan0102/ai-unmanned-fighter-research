# Part 91. When session weights reverse a comparison

19 December 2026. I used the frozen AP and ROC AUC endpoints at commit 63dc467. I chose this question after seeing the single-session deletion and metric disagreement. The weight analysis is exploratory. No new model was trained. This [paper and release](../09_compilation/paper_v1/README.md) supersedes the earlier outline for manuscript status only.

## New calculation

I measure total variation as half the sum of absolute changes to the twelve session weights. For each endpoint, at most the spread between the largest and smallest session values can be gained per unit of moved weight. A direct transfer attains this bound up to the donor's original weight of 1/12. All four ties occur before that limit. Under the product set of allowed labels the two extrema are attainable. The two metrics share the same extreme sessions here. That coincidence enables one transfer to make both signs agree for every allowed assignment.

| Endpoint reaching a tie | Weight moved in percentage points | Direction |
|---|---:|---|
| AP lower | 4.616506 | July to September |
| AP upper | 4.836267 | July to September |
| AUC upper | 3.315083 | September to July |
| AUC lower | 3.800596 | September to July |

July denotes 2018-07-30-16 and September denotes 2018-09-11-15. A five-point transfer leaves the donor at 3.333% and the recipient at 13.333%. These examples show possible comparisons, without estimating real deployment frequencies. Weighting by session row count instead leaves AP positive and AUC negative. On UAV-SEAD, any convex average of the three unchanged fold AP differences is negative. Changing the fold contents would be a different question.

The [exact calculation](../09_compilation/paper_v1/sensitivity.py) uses stored rational endpoints. A [separate check](../09_compilation/paper_v1/verify_lp.py) solves four linear programs using exported CSV values and checks all eight endpoints of the two examples. The solver did not receive the extreme-session indices as constraints. No physical timing coverage, population inference or independent personnel replication is claimed.

## Priority and verification

I searched for ALFA with UAV-SEAD and unlabelled training, paired AP under incomplete judgments, AUC with selective verification, total variation extrema and the unresolved bag-design and contamination leads. This targeted search cannot establish absence of prior work.

* [Wang et al., Aerospace](https://doi.org/10.3390/aerospace13121178) already use ALFA and UAV-SEAD with disjoint evaluation groups. The publisher abstract and selected method descriptions concern forecasting and alarms. I do not claim priority for combining datasets or infer that their entire paper excludes other analyses.
* [Charalambous et al.](https://arxiv.org/abs/1301.4763) treat extremal linear objectives under total variation constraints. I checked the abstract and derived the short finite transfer argument directly, without relying on an unverified theorem number or a shared convention for scaling distance.
* [Li](https://arxiv.org/abs/2612.01729) and Carterette et al. remain prior foundations. The [earlier reading record](part_80_closest_methods_full_text_review.md) and [unresolved access findings](part_89_literature_followup_and_priority.md) still apply. The newly indexed SSRN result did not establish full methods for P59. P52 and S42 remain unresolved. No new-method or first-in-literature claim is supported.

Tectonic compiled the manuscript in six public layouts. I reviewed rendered pages and checked headline values, links and anonymous text. Earlier builds had long URLs and a default Elsevier submission footer. I replaced the URL with a labelled link and suppressed the submission wording. The IEEE build reports font substitutions during class setup. This is a layout preview, not PDF eXpress validation. Public sources omit personal contact details. AI assistance is disclosed. The ZIP replay used an extracted temporary directory, isolated Python for rational arithmetic and the normal installed SciPy environment for the LP check after isolated Python excluded those dependencies. The author must review and approve any submission.
