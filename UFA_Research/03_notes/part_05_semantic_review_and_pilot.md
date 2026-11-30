# Semantic-consistency review and development pilot

Date: 30 November 2026. I have prepared a development scaffold, not completed a benchmark experiment or established novelty.

## Prior work I checked

**P14: Huang et al. (EACL 2021), On Robustness of Neural Semantic Parsers.** I examined the abstract and PDF pp.3-4. It evaluates meaning-preserving input perturbations while retaining logical-form references; its construction process includes human filtering of some generated perturbations. This is direct prior art for robustness testing of structured interpretation. I cannot claim that pairing paraphrases with an unchanged structured meaning is new. https://aclanthology.org/2021.eacl-main.292/

**P15: Srikanth, Carpuat and Rudinger (TACL 2024), How Often Are Errors in Natural Language Reasoning Due to Paraphrastic Variability?** I checked the abstract, metric discussion, and collection/validation sections (especially PDF pp.3-4,7-8). Its consistency metric includes pairs that are both wrong; it is complementary to accuracy, not a substitute. It also distinguishes label-preserving paraphrases from strict semantic equivalence. Its validation work supports checking contextual meaning rather than assuming any fluent rewrite is equivalent. I will not call my all-variant-correctness measure their metric. https://aclanthology.org/2024.tacl-1.63/

**P16: Saparina and Lapata (Findings ACL 2025), Disambiguate First, Parse Later.** I screened the abstract and introduction. Ambiguity resolution before logical-form parsing is already an established research direction. The paper's text-to-SQL setting differs from my candidate task, but clarification is not a novel mechanism merely because I use aviation-themed examples. Detailed methods review remains pending. https://aclanthology.org/2025.findings-acl.863/

**P17: Cho, Ruberto and Terragni (ICSME 2025), Metamorphic Testing of Large Language Models for Natural Language Processing.** I screened the abstract and selected framework/catalogue passages (PDF pp.3-4). It formalises relations between related inputs and outputs. My pilot uses both unchanged-output relations and changed-output controls, following this established testing perspective. I keep the visible task contract constant rather than changing it along with each example. Full methods/results review remains pending. https://arxiv.org/abs/2511.02108v1

I archived the four PDFs, page-labelled text, title renders and download hashes. This is a targeted review, not a claim of full reading or reproduction of all four papers.

## What this changes

I am treating the candidate study as an application/replication with a possible extension. I have not found evidence sufficient to claim a novel algorithm, unique benchmark, or complete unmanned-aircraft solution. Before a full study, I still need to justify why the selected task distribution has value beyond existing semantic-parsing benchmarks.

## Pilot I constructed

I defined a fictional survey-record interpretation task. Given a fixed contract and one instruction, a future system would return proposed metadata or identify why no record can be prepared. It does not create real records, authorise flights, issue aircraft commands, evaluate physical feasibility or implement flight control.

I created 12 source cases, each with three related wording variants: 36 development examples. Five groups have complete metadata, five need clarification, one explicitly prohibits record creation, and one asks for an unsupported operation. Each group remains entirely within the development split.

I added two changed-meaning controls: D002/D011 distinguish MSL and AGL references; D001/D012 distinguish the same numeric height stated in feet and metres. The purpose is to prevent a future consistency score from rewarding a system that collapses genuinely different meanings. I do not convert between AGL and MSL without terrain information.

For the mathematical unit checks I use the international foot, exactly 0.3048 metres, documented by NIST (S07). Thus 100 feet is 30.48 m and 50 feet is 15.24 m. These numbers are fictional metadata examples, not recommended flight heights or measured aircraft data. https://www.nist.gov/pml/us-surveyfoot/revised-unit-conversion-factors

## Reference integrity

I keep model-visible instructions separate from reference interpretations, family labels and rationales. Logging IDs are not intended for inference prompts. Reference labels are provisional and explicitly lack independent annotation. The mechanical validator checks identifiers, file alignment, allowed fields, within-group reference equality, contrast definitions and selected unit conversions. It does not establish the truth of the natural-language annotation.

I designed the examples to make missing information and contradictions conspicuous. This makes them suitable for checking task plumbing, but weak evidence about naturalistic language. A future model achieving every pilot case would still not establish research novelty, generalisation or real-world reliability.

## Where I go next

1. Audit the task's usefulness and label interpretations, including independent review before stronger annotation claims.
2. Implement a competent conventional parser for this bounded development task, documenting its limits rather than deliberately weakening it.
3. Measure one feasible local model on development cases only, with fixed observable inputs, versions and timing boundaries.
4. Decide whether the model supplies useful coverage beyond the baseline. If the task is too trivial or the novelty case remains weak, revise the scope instead of manufacturing a positive finding.
5. Design a genuinely held-out, broader evaluation only after the pilot and research question are defensible. Simulation remains a separate later stage.

All current counts describe constructed data and successful integrity checks. There are no model accuracy numbers, participant findings, or aircraft performance results in this batch.
