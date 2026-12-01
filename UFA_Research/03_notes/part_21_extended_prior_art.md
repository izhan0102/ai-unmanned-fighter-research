# Part 21 — Extended prior art and the contribution decision

Date: 1 December 2026. Targeted primary-source reading, not a systematic review. I do not establish novelty. Four additional PDFs are archived with hashes; the total archive length is not a claim of complete reading.

## P24: Proof-Carrying Code, Necula, POPL 1997

Source: https://homes.cs.washington.edu/~mernst/teaching/6.893/readings/necula-popl97.pdf — scanned PDF; text extraction is blank. I visually read PDF pages 1–4, including the producer/consumer diagram and specification discussion. I did not review the remaining formal derivations or reproduce the case studies. The author-hosted related project https://people.eecs.berkeley.edu/~necula/ISSS02/ is a separate 2002 work, not the implementation of this archived 1997 paper.

The consumer defines a formal policy and checks a producer-supplied proof. Correctness depends on that policy, its logical foundations and the validator. The paper distinguishes certification from validation and execution; it describes verification conditions and application-specific invariants. A source span and arithmetic identity are not such a proof of unrestricted English meaning.

My inference: the general idea of distrusting a producer while checking accompanying evidence is longstanding. I must not brand a span certificate as a new proof-carrying method or inherit PCC's formal guarantees.

## P25: Constrained Language Models Yield Few-Shot Semantic Parsers, Shin et al., EMNLP 2021

Source: https://aclanthology.org/2021.emnlp-main.608/ — PDF pages 2–4 read; pages 3–4 visually checked. Other case-study/results sections have not been fully reviewed in this pass. Author-linked artifact: https://github.com/microsoft/semantic_parsing_with_constrained_lm (metadata verified separately; not executed).

The approach maps natural utterances to canonical utterances and then mechanically to meanings, with grammar-constrained continuation. It separates few-shot dynamic prompting from fine-tuning and specifies a next-token constraint interface. The reviewed Overnight example uses a grammar/trie and pre-existing crowdsourced paraphrases. The constrained representation narrows legal outputs; choosing the right meaning still depends on the language model.

My inference: proposing that an LLM handles varied wording while a formal layer maps canonical forms to structured meanings is already close prior art. Our new witness experiment does not reproduce this method and cannot establish superiority over it.

## P26: SynCode, archived arXiv 2403.01632v1 (2024)

Source: https://arxiv.org/abs/2403.01632v1 — PDF pages 1–4 read, pages 2–3 visually checked. The downloaded v1 PDF's title is *Improving LLM Code Generation with Grammar Augmentation*, whereas the current index/search lead uses *SynCode: LLM Generation with Grammar Augmentation*. The version-specific title and hash govern our citation; do not silently substitute later-version claims. Formal proofs, all benchmarks and appendices were not fully reviewed. Artifact: https://github.com/uiuc-focal-lab/syncode (metadata verified; not executed).

The reviewed method uses an incremental parser and an offline DFA mask store to restrict generated tokens according to a context-free grammar. Its syntactic properties are conditional on the specified grammar and implementation conditions. These are distinct from matching the intended natural-language request.

My inference: syntax-constrained generation is not our innovation; neither JSON validity nor valid arithmetic alone establishes intent. We have not implemented a SynCode baseline.

## P27: Runtime Assurance of Aeronautical Products: Preliminary Recommendations

Primary NASA report: https://ntrs.nasa.gov/citations/20220015734 — PDF pages 7–8 and 11–12 read; pages 7–8 visually checked. These are printed pages 3–4 and 7–8. This is a preliminary technical report, not a claim of current regulatory compliance or approval.

The report distinguishes monitoring, verification and assurance with triggered alternatives. It discusses input assurance, monitoring, decision logic and a backup function. Reviewed recommendations address specification correctness, requirements-to-code traceability, operational-domain consistency, trusted inputs and common-cause independence. A monitor's label does not supply the necessary evidence by itself.

My inference: our offline text checker is not an aircraft runtime-assurance system. It supplies no demonstrated backup behavior, state estimation, integration timing or independent monitor correctness. The aircraft relevance map in Part 23 keeps those missing elements explicit.

## Search and artifact limits

Queries covered proof-carrying checking, constrained semantic parsing, language-theoretic recognition and civil aviation assurance. This does not exhaust typed extraction, candidate-conditioned checking or all 2026 work. S13 LangSec and the recently found PAPI workshop lead remain incomplete reading leads; I do not use them to assert a gap. P24, P25 and P26 already defeat broad novelty claims for producer/checker certificates and grammar-constrained interpretation.

## Decision before promotion

I do not promote the source-span mechanism as a novel solution. I implement it only as a falsifiable, limited ablation: does literal occurrence plus dimension-correct arithmetic suffice? A small frozen challenge and cached-output replay can answer that without a long new inference study. A negative result is recorded in Part 22. It is not a field-wide discovery claim.
