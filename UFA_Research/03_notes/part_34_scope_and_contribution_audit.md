# Part 34 — What the project is testing and what could become a paper

Date: 1 December 2026. Research scope and prior-art audit, not a new prediction experiment.

## The question in plain language

The current numerical study asks whether current engine age/settings/sensors help estimate remaining operating cycles, and how uncertain that estimate should be. I fit small standard ridge regressions and constant baselines to simulated civil turbofan trajectories. A separate set of engines supplies absolute prediction errors used to form intervals. I then evaluate point error, interval coverage and width on other engines. The local language model is not this numerical predictor, and Qwen has not been trained or fine-tuned.

Coverage means the fraction of evaluated outcomes inside their intervals; it is not flight safety, probability of a successful mission, or probability that one particular engine is safe. Wider intervals can cover more outcomes while becoming less useful. A cycle is a dataset operating step; I have not established a conversion to flight hours, fuel, maintenance cost or engine failure probability in service.

The earlier language-interface study is a separate offline experiment on fictional, unarmed metadata instructions. It examined literal evidence, context interpretation and rejection of unsupported inputs. It is not connected to an aircraft, maintenance controller or these regressions. Combining the two strands in a repository does not demonstrate integration.

## Connection to the original aircraft goal

Engine health prediction is relevant to the general subject of aircraft reliability. This project has no evidence that these civil simulated engine results transfer to a fighter engine or aircraft. The numerical study does not model airframe, propulsion physics, energy, navigation, sensor hardware, flight dynamics or autonomous operation. The broader original aspiration remains a motivation, not an achieved system or a defensible whole-aircraft development claim. Public high-level aircraft source work in Parts 25–27 is separate from fitted maintenance models.

I allowed the maintenance pilot to grow without making its limited role clear enough. I should retain the evidence and correct the framing, rather than treat another allocation sweep as progress toward developing an entire unmanned jet.

## Targeted current prior art

P31 already established conformal RUL intervals on C-MAPSS; the earlier Part 28 reading scope remains unchanged. Adding engine-disjoint calibration or an interval around a RUL prediction is not my method contribution.

P34, Das and colleagues (arXiv v1, 30 June 2026), studies fitting/calibration allocation and interval efficiency, with model-dependent theory and examples. I reviewed its introduction and selected regression examples, not its entire proof. Its linear-regression illustration has assumptions different from our weighted, correlated trajectory rows. It blocks an originality claim based simply on exploring split ratios; it does not prove our 40/40 configuration optimal. [Primary source](https://arxiv.org/abs/2606.31600v1).

P35, Domingues and Ather (publisher date 22 October 2026), reports C-MAPSS interval comparisons including ridge, engine-level splits, coverage/width and failure-regime or shift analyses. I reviewed selected methods and data-availability pages. Its capped targets, historical features and terminal evaluation differ from ours, so numerical scores are not directly comparable. Its reported results and code were not reproduced; journal quality was not assessed. The article is prior evidence that average coverage alone and width tradeoffs are already studied, not independent confirmation of our findings. [Primary source](https://doi.org/10.55529/jaimlnn.62.106.119).

This is a targeted overlap check, not an exhaustive systematic review. A different checkpoint, laptop, local model or source dataset configuration does not by itself establish novelty. The absence of an exact matching search result would not prove a new discovery.

## What the actual evidence supports

| Evidence | Supported statement | Unsupported extension |
|---|---|---|
| Frozen parser challenges and saved model outputs | Specific documented failure modes and bounded repairs | General natural-language understanding or operational aircraft authority |
| First and repeated FD001 training splits | Baseline-sensitive errors and sensor signal in this specified simulation setup | A new RUL algorithm or physical fighter-engine accuracy |
| Fixed fitting/calibration budget study | A 40/40 development candidate with an observed coverage/width/error tradeoff | Optimal allocation, a universal coverage repair, or a new splitting theory |
| Predefined official cycle-100 evaluation | Primary 65/70 versus 61/70 coverage, wider intervals and worse RMSE | Whole-fleet guarantee, direct terminal-benchmark superiority, or an untouched test for later tuning |
| Public aircraft literature archive | Source-backed context and explicit model/data gaps | Validated full aircraft, digital twin, onboard computer or simulator |

## Evaluation assumptions that must remain visible

1. Training-development unit lifetimes were inspected before the first split. Model-disjoint data are not investigator-blinded data.
2. Repeated partitions reuse known engines. Ten seed results and repeated test predictions do not multiply the number of independent engines.
3. Changing fitting/calibration allocations changes both sets. The comparison cannot isolate calibration size as the cause.
4. The official cycle-100 rule excludes 30 shorter trajectories. Selection on recording duration can alter the evaluated population; no fleet-wide coverage claim is justified. Eligibility and label reconstruction used future trajectory length for retrospective evaluation, not predictor inputs.
5. Training on many weighted cycles is allowed for the predictor; it does not by itself invalidate split conformal calibration. What needs justification is exchangeability of calibration and the intended evaluation units/scores, especially after selection. No such guarantee has been demonstrated here.
6. Absolute-residual intervals and marginal coverage do not establish maintenance utility. No decision policy, cost model or externally justified acceptable-width threshold has been validated.
7. FD001 official test outcomes have now been examined. Any later adaptation must disclose this access rather than call the same test untouched.
8. An independent arithmetic checker is separately implemented software, not an independent laboratory or a physical validation.

## Paper decision and next gate

The immediate defensible output is a reproducible pilot/evaluation report about simulated maintenance uncertainty. It could contribute learning and transparent replication, but this audit does not establish a publishable original-method claim. I should not write a paper titled as a complete unmanned-fighter development solution using these results.

I retain the current maintenance and language-interface outputs as separate pilot studies. I will not make further adaptive FD001 allocation/model changes simply to improve a score. To return to the original unmanned-aircraft motivation, the next work is problem selection from public, non-weapon aircraft evidence: choose one measurable systems limitation, identify an applicable public dataset/reference model and closest methods, and state a falsifiable hypothesis plus the proposed difference before implementation. Aircraft architecture discussion can provide context, but cannot turn component scores into a whole-system demonstration.

Before another substantial experiment, the proposal must name its data and observation unit, target and checkpoint, closest primary prior art, proposed contribution, computing feasibility, independent evaluation plan and failure criteria. If physical quantities are involved, units, assumptions and applicable reference-system evidence must be explicit. A failed novelty or data gate means revising the question, not manufacturing a discovery or promising publication. Combat targeting and weapon-use implementation remain outside this work.

Compilation should wait until the claim fits the evidence and a contribution survives this gate. No final paper text or final publication title is selected in this batch.
