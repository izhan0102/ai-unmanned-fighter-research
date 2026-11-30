# Reference review and the next evidence gate

Date: 30 November 2026.

I have measured two local-model conditions and one conventional baseline on development fixtures. The JSON-only follow-up produces parseable JSON but still matches only 13 of 36 provisional references. Repeating model runs cannot establish that those reference meanings are correct or that the task distribution is meaningful.

I prepared `04_data/reference_review_v0_1`, containing a shuffled blank form, the unchanged contract, an exposure/assistance declaration and packet provenance. The preparation script reads instructions and the contract, not reference answers or model predictions. It keeps the source-ID mapping separately in the logs. No reviewer has completed this packet. The public repository still contains the answers, so the packet is only answer-withheld in its own contents, not a guarantee of blinding.

The completeness validator checks IDs, unchanged instruction text, declared completion, required rationales and output structure. It permits documented ambiguity without a forced answer. It cannot establish expertise, independence or the correctness of a rationale. Five synthetic validation tests passed; those fixtures are software checks and are not real reviews.

I ran the validator on the actual blank packet and confirmed that it rejects it as incomplete. I retain that result separately. I have not changed the historical references or pilot scores.

I also wrote `00_admin/unseen_evaluation_gate_v0_1.md`. It defines decisions needed before an unseen evaluation: independent authorship if feasible, an honest sampling claim, source-cluster separation, frozen systems and scoring, predeclared failure handling and explicit analysis. It does not assert that a new held-out dataset exists or that a sample size has been justified.

The immediate human step is to have a classmate or lecturer complete a copy of the review packet without consulting existing answers or model outputs. I then retain their initial answers, compare disagreements and document any adjudication. If that is unavailable, I keep labels provisional and frame the eventual output as exploratory. This is a real evidence limit; I cannot remove it by generating another review myself.
