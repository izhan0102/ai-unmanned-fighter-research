# Part 62: closest work rules out the broad novelty claims

2 December 2026. I compared nine primary research/software sources. This is a bounded narrative review, not a systematic search or proof of priority. The [comparison matrix](../04_data/novelty_decision_v0_1/closest_work_matrix.csv) records exact reading depth, local source hashes, overlap and unresolved distinctions. Ten executed search queries and selection limits are logged separately.

| Existing source | Relevant overlap | Consequence for my claim |
|---|---|---|
| P40 AeroTSBoost | Already excludes ALFA's no-ground-truth sequence | Exclusion itself is not new |
| P41 federated flight study; P42 FG-DeformT | Grouped evaluation and training-only transformations | These safeguards cannot be my invention |
| S34 SplitTrace documentation | Recording ancestry, interval evidence and unknown metadata | A generic provenance contract has existing software precedent |
| P43 UAV-SEAD | Multiple class memberships and approximate annotation regions | These are documented source definitions, not discoveries |
| P44 Wu and Keogh | Challenges unreliable comparisons based on flawed benchmarks | Dataset-quality criticism is an established research direction |
| P45 TSB-AD | Combines integrity, metric reliability and benchmarking | Combining those topics is not a new general method |
| P46 Takahashi et al. | Explicitly handles contaminated unlabelled data through PU learning | Unknown-is-not-normal is not a new principle |
| P47 uavews rehearsal | Evidence-aware labels, uncertainty and provenance gates | Those broad schema ideas already appear in related work |

New primary screens: [P44, arXiv v5](https://arxiv.org/abs/2009.13807v5), [P45 official proceedings abstract](https://papers.nips.cc/paper_files/paper/2024/hash/c3f3c690b7a99fba16d0efd35cb83b2c-Abstract-Datasets_and_Benchmarks_Track.html), [P46 arXiv v3](https://arxiv.org/html/2405.18929v3), and [P47 publisher text](https://doi.org/10.3390/data11090247). P44/P45 were abstract screens; P46 reading covers the abstract and introduction/related-work sections, not a verified proof or reproduced result. P47 reading concerns provenance/limitations only, not sensing or early-warning implementation. Its synthetic rehearsal is a different task. I do not compare any of their published scores against ours.

P46's initial arXiv version dates to 2024 and the reviewed v3 to September 2026. Its journal issue is dated 2027; I do not use that future issue date as evidence it was unavailable before our work. Existing P40–P43/S34 source snapshots were reused rather than silently refreshed.

The searched sources do not establish that my exact artifact-specific paired calculation has already been published. Conversely, failing to locate it does not prove novelty. I have no defensible new-method distinction. The remaining candidate is a narrow empirical reproducibility study, whose usefulness depends on what the added control reveals and whether related empirical work already answers the same question.
