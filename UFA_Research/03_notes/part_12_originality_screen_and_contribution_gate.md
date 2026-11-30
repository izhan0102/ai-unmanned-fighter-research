# Originality screen and a contribution that can be tested

Date: 30 November 2026. My goal is a defensible original contribution, not an unsupported first-in-the-world claim. I cannot guarantee publication acceptance or recognition. Current results are exploratory development measurements, and novelty remains unestablished.

## What I have already measured

The 4B configuration matches 35/36 provisional references on the original development cases, compared with 13/36 for the smaller JSON-only configuration. Targeted checker probes then produce eight false agreements and eight false flags among 23 labelled authored candidates. These probe counts are not model error rates or an estimate of real-language prevalence. They motivate a question about the checker itself; they do not constitute a discovery that verification can fail.

## Additional prior-art screen

I screened primary publisher/author abstracts and metadata, not complete papers. Search families and unresolved comparisons are recorded in `04_data/novelty_screen_v0_1.json`. This targeted search is not exhaustive and cannot establish absence of prior work.

| Source | Established overlap | Consequence for my claims |
|---|---|---|
| [P18 PICARD, 2021](https://aclanthology.org/2021.emnlp-main.779/) | Incremental parsing constrains generation | I cannot claim parsing-constrained output as new |
| [P19 Synchromesh, 2022](https://arxiv.org/abs/2201.11227v1) | Decoding constraints include scope, types and contextual rules | I cannot call a semantic constraint checker a new idea by itself |
| [P20 CheckList, 2020](https://aclanthology.org/2020.acl-main.442/) | Structured behavioural tests expose capability failures | My targeted probe categories are a diagnostic application, not a new testing paradigm |
| [P21 Art of Abstention, 2021](https://aclanthology.org/2021.acl-long.84/) | NLP selective prediction trades answering against error | Abstention and reporting its cost are not novel concepts |
| [P22 Calibrated Interpretation, 2023](https://aclanthology.org/2023.tacl-1.69/) | Confidence/calibration are studied for semantic parsing | Small-model calibration or new challenge examples need a direct methods comparison |
| [P23 Did You Mean...?, 2023](https://aclanthology.org/2023.emnlp-main.159/) | Confidence-based interpretation balances errors and usability | Rephrasing or withholding interpretations is not a new contribution by itself |
| [S13 LangSec project](https://langsec.org/) | Input recognition should follow an explicitly specified language | Full recognition rather than substring extraction is established engineering |

These sources invalidate broad firstness claims. They do not demonstrate that the precise proposed experiment has already been conducted, nor demonstrate the opposite. Full methods, related work, artifacts and forward/backward citations must be checked before selecting a novel claim.

## Candidate question, not a discovery claim

**For bounded fictional metadata interpretation, how does checking complete input coverage change false agreement and false rejection compared with schema-only checks and parser agreement, when compared at similar answer coverage and measured local cost?**

The possible contribution is an auditable comparative evaluation and a clearly delimited method, if detailed prior-art review confirms a meaningful difference. A method that fixes only bugs I introduced in a weak baseline is not enough. I need strong existing recognizers/selectors, an honest task distribution and evidence of practical value. Aviation words alone do not create an aviation research contribution.

## What I would build and why

I would define an explicit small input language and implement a full recognizer with a typed meaning representation. It must account for complete quantity expressions, units, site selection/exclusion and a bounded set of negation forms. It must not discard unknown text or silently use the suffix of an unsupported number. Outside its declared grammar, it returns a coverage abstention, not an invented semantic answer.

An audit record would retain consumed spans, interpretation roles, units and exact conversions. Merely covering every token does not prove correct scope or meaning; grammar productions and semantic rules must be tested separately. A trace is evidence of what the implementation did, not independent truth. I will not describe a trace or a checksum as a formal proof.

Inside a fully specified grammar, an independently implemented arithmetic checker can compare exact rational conversions with generated meanings. A benchmark generated from a formal meaning/grammar can have construction-defined labels without pretending a person annotated them. That supports a synthetic language claim only; it cannot substitute for human interpretation evidence on unrestricted natural language. Using the same parser to generate and validate all gold labels would introduce circularity.

If the recognizer already determines the complete meaning on every covered input, the parser alone is an essential baseline: the LLM may add cost without information. The study must permit that negative conclusion. I will not design the comparison so the LLM is guaranteed to look useful.

## Evidence needed to advance

1. Complete the closest-method review and identify an explicit, bounded difference. Reject the novelty claim if an equivalent published artifact already exists.
2. Freeze a revised contract/grammar and error taxonomy before implementation and further model experiments. Keep original contracts/results unchanged.
3. Preserve existing fixtures as development data. Define a separate evaluation-generation procedure and disclose common authorship, template leakage and any lack of independent review. Never claim independently authored unseen evaluation where it does not exist.
4. Compare schema-only checks, original parser agreement, a full recognizer, parser-only output and an abstain-all control. Include a suitable published-method baseline if it fits the same task; label an adaptation rather than call it a faithful reproduction without evidence.
5. Measure false agreement and withholding of correct outputs alongside coverage, unresolved cases and resource use. Compare at similar coverage where feasible. A checker that withholds everything must not look successful because it has no observed accepted errors.
6. Show ablations: remove full-consumption checking, number handling or scope handling one at a time. Demonstrate whether each changes the declared error types; do not infer a general mechanism from one case.
7. Document unsuccessful cases and results. A small patch set that only memorises known probes remains engineering development, not a demonstrated research contribution.

## Conditional guarantees I can and cannot seek

For a specified finite grammar and a verified implementation of its meaning rules, I can seek conditional statements about accepted strings in that grammar. That does not prove that arbitrary English has been understood or that the grammar captures a user's real intent. Exhaustive tests over a finite enumerated subset establish only that subset, not all possible inputs. No such proof or exhaustive enumeration has been completed here.

Neither 100% publication acceptance nor universal semantic correctness follows from a perfect finite benchmark score. Recognition is outside the experiment's control. What I can make reviewable is the problem definition, prior-art comparison, implementation, raw data, failures and reproducibility. A well-supported replication or negative result is preferable to an invented discovery.

## Current decision

I retain the five-step plan but insert this contribution gate before more code. The immediate implementation target is a separately versioned recognizer/checker specification, not another promise of accuracy. No model run, validator fix, new achieved result or proven novel method is claimed in this batch. A complete fighter-aircraft development solution is not supported by these language-interface experiments.
