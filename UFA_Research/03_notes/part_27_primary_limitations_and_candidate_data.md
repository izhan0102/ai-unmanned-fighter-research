# Part 27 — Primary limitations and a reproducible-data candidate

Date: 1 December 2026. Status: targeted source reading and descriptive data audit, not a new model experiment or a selected novel contribution. Research remains non-weapon aviation. This does not replace the broader unmanned-aircraft question with a claimed fighter-development solution.

## Progress retained

The archive contains primary-source reading records, fixed local-model measurements, counterexamples, negative checker results and a bounded context repair. The repaired grammar matches 264 new construction-labelled interpretations, withholds 216 declared boundaries and flags 28 earlier wrong acceptances. Same-author constructions are not representative operator language; pretrained Qwen weights remain unchanged. The aircraft source timeline separately distinguishes historical configurations, dates, plans and reported achievements. No aircraft capability or field-wide novelty is established.

## P28: a source-stated reproducibility limitation

The full 26-page public PDF is now archived. I read the introduction and conclusions, with selected inspection of context/limitations on PDF pages 1–3 and 23–24; pages 2 and 24 were visually checked. I did not perform a complete methods review or reproduce its aircraft model.

On PDF page 2 the authors state that their flight-test data were restricted at publication and that physical-unit numbers are omitted. This is stronger evidence than merely failing to locate a dataset. It is a statement in a 2020 paper, not a determination of present-day legal status or proof that no later public dataset exists. I do not seek restricted data or reconstruct omitted physical values. [Primary NASA PDF](https://ntrs.nasa.gov/api/citations/20200002775/downloads/20200002775.pdf).

The reviewed conclusions emphasize model complexity, instrumentation quality and the importance of prior structural information. My inference: a public article and partial plots are insufficient grounds for claiming a faithful, validated reproduction. Missing source data cannot be repaired by inventing parameters or asking an LLM to supply them.

## P29: continuing work is dated evidence

The 16-slide presentation is now archived. I skimmed extracted slide text, substantively reviewed the title and continuing-work slides, and visually checked slides 1 and 14. Numerical parameter tables were not reconstructed or used as a model. The title slide confirms the January 2023 workshop context.

Slide 14 describes additional modelling coverage, measurements and validation work as continuing tasks. Those are the author's research plans at that time, not evidence that the same issues remain unsolved in December 2026 or are novel topics for our paper. [Primary NASA presentation](https://ntrs.nasa.gov/api/citations/20220019228/downloads/2023_scitech_grauer.pdf).

## A separate civil-maintenance data candidate

NASA's PCoE repository explicitly links a simulated commercial turbofan degradation dataset. I followed its first turbofan dataset link, cached the 12,429,152-byte outer ZIP locally, verified both outer and nested ZIP integrity and recorded hashes. The inner archive contains the dataset README and training/test/RUL files. This is public simulated maintenance data, not measured fighter-engine data, X-56 flight data or evidence of aircraft autonomy. [NASA PCoE repository](https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/).

The raw archive stays in the ignored local dependency cache; the repository retains the official source link, exact hashes, unmodified README, inventory, derived training-run counts and plot provenance. The cached archive includes a paper which is not treated as reviewed in this batch. I make no blanket redistribution or licensing assertion for every archive member.

Only the four training text files were numerically inspected. Test trajectories and test-RUL values were not analysed; CRC checking of the complete ZIP is not an evaluation of those values. No estimator was fitted. Reading a dataset's training partition is not training the Qwen model or any other model.

| Training subset | Observed units | Rows | Columns | Observed training run length, cycles |
|---|---:|---:|---:|---:|
| FD001 | 100 | 20,631 | 26 | 128–362 |
| FD002 | 260 | 53,759 | 26 | 128–378 |
| FD003 | 100 | 24,720 | 26 | 145–525 |
| FD004 | 249 | 61,249 | 26 | 128–543 |

These are descriptive counts from the acquired training bytes, not prediction results. Each observed unit's cycles begin at one and are contiguous. The figure shows observed simulated training trajectory lengths, not predicted remaining useful life or physical-engine endurance.

## Documentation discrepancies preserved

The README lists 248 FD004 training trajectories; the acquired training file contains 249 unit IDs. I record the mismatch without modifying the source or asserting the true test count. The README's 26-column description allocates five non-sensor columns, yet its final numbering example calls the last field sensor 26. The observed width and stated first five fields imply 21 sensor columns. Source text, measured width and our interpretation are kept separate.

The inventory also distinguishes exactly constant sensors from merely low-variation sensors; it does not copy a conventional feature-drop list or select features based on test data. These checks are data-quality prerequisites, not a claim of a new scientific discovery.

## Research decision and next gate

X-56A remains a high-level literature case until adequate public reproduction evidence is established. A civil engine-health study is a candidate experimental strand because it offers inspectable time-series data relevant to aircraft maintenance. It is not an unmanned-fighter model or a silently selected final paper topic.

Before fitting even a small predictive baseline: review the dataset-generating paper and closest maintenance/uncertainty studies; verify provenance and usage terms; define one falsifiable question; freeze an engine-disjoint development/validation split; and specify causal preprocessing, baseline comparisons, missing-data assumptions and evaluation measures. Do not split correlated cycle rows randomly or use test-RUL values to choose methods. Such design choices need their own protocol and evidence; none is claimed as novel here.

If a convincing gap does not survive that review, retain the source/data audit and choose another supported unarmed-aircraft question. Compilation remains deferred. The contribution must follow the evidence rather than a preferred title or a desired discovery.
