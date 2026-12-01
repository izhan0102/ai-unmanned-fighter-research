# Part 28 — What the next experiment can establish

Date: 1 December 2026. Targeted primary-source review followed by a frozen, explicitly non-novel feasibility question. Source PDFs and selected page renders are archived. Complete papers are not claimed fully read unless stated.

## P30: source of the simulated maintenance benchmark

*Damage Propagation Modeling for Aircraft Engine Run-to-Failure Simulation* (Saxena, Goebel, Simon and Eklund, 2008) was extracted unchanged from the NASA-linked dataset archive. I reviewed the abstract/introduction and pages 6–8 on data generation, competition design and scoring; page 7 was visually checked. The simulator's engineering implementation was not reproduced.

The paper describes simulated deterioration/noise and a model-defined end-of-life criterion, not observations from a fleet of failing physical fighter engines. It also distinguishes complete training trajectories from truncated evaluation trajectories and explains why evaluation objectives matter. The historical competition data are related context, not an assertion that every competition detail is identical to all four later FD subsets.

My inference: a regression score on this dataset estimates performance for that simulation/evaluation contract. It does not validate physical engine remaining life, operational maintenance decisions or autonomous flight. We must state the target and evaluation endpoint rather than silently import leaderboard conventions.

## P31: conformal RUL prediction is established prior work

*Conformal Prediction Intervals for Remaining Useful Lifetime Estimation* (Javanmardi and Hüllermeier), archived arXiv 2212.14612v1, has a January 2023 title-page date and December 2022 arXiv stamp. I reviewed pages 1, 3–8, especially residual calibration, dependence, grouped splitting and evaluation design; pages 4 and 7 were visually checked. Later versions and the full published implementation were not reproduced. [Primary version](https://arxiv.org/abs/2212.14612v1).

The method already combines RUL predictors with split conformal intervals, separates model fitting and calibration, discusses exchangeability and evaluates engine-grouped partitions. Its reported models include gradient boosting and convolutional networks. Therefore neither adding conformal intervals nor separating engine units establishes our novelty.

The archived v1's upper-cap prose and displayed equation 15 use inconsistent directions (`max` appears in the formula). We preserve the source and do not copy that expression into our code or infer an implementation error from the printed formula alone. Our feasibility target is explicitly uncapped final cycle minus current cycle; no claim to reproduce its capped experiments follows. Its data table also independently agrees with the 249 FD004 training units observed in our source audit. Neither observation is advertised as an original scientific discovery.

## P32: strong-baseline and preprocessing controls already exist

*Operating-Condition Normalization in C-MAPSS: Matched Historical Baselines, Multi-Seed Robustness, and Prognostic-Score Trade-offs* (Adeel, archived arXiv 2611.28759v1, November 2026) was reviewed on pages 1–3 and selected release/limitations text on page 11. Page 2 was visually checked. It is a preprint; its code and numerical results were not independently reproduced. [Primary version](https://arxiv.org/abs/2611.28759v1).

The paper controls engine partitions, causal history and training-only preprocessing, includes constant/age and richer comparators, and distinguishes retrospective exploration from a clean confirmatory evaluation. It reports that apparent gains depend on the comparator and objective. These are close precedents for a baseline audit, not an open gap we can claim simply by using the same ideas.

My inference: our immediate experiment should test whether a modest pipeline is worth pursuing and expose bad assumptions, rather than announce a new RUL method. Its small single-condition FD001 checkpoint differs from this multi-condition audit, but difference alone does not establish a contribution.

## P33: interval coverage has assumptions and a scope

*A Gentle Introduction to Conformal Prediction and Distribution-Free Uncertainty Quantification* (Angelopoulos and Bates, arXiv 2107.07511v6) supplies the primary recipe and assumptions. I read the title and selected pages 4–6; page 5 was visually checked. The remainder of this long tutorial was not reviewed in this pass. [Primary version](https://arxiv.org/abs/2107.07511v6).

The reviewed theorem uses fresh i.i.d. examples and states marginal coverage; useful intervals still depend on the predictor/score. We use the standard absolute-residual rank construction and do not claim to have demonstrated exchangeability for deployed engines or any subgroup guarantee. A realized fraction from 20 engines can differ from the nominal level without proving that the mathematical theorem is false.

## Concrete question, before fitting

At cycle 100 of simulated FD001 training engines, do current settings/sensors reduce internal-validation error relative to an age-only model? How does that comparison change when a constant baseline and interval widths/coverage are shown?

The source inventory had already established all training units reach this checkpoint; run lengths were previously inspected. The explicit 60 fitting / 20 calibration / 20 validation unit IDs, fixed alpha=1 ridge arms, uncapped labels, causal feature policy and interval rule were frozen before first fitting. The holdout is model-disjoint but not claimed investigator-blinded or an untouched official benchmark test.

This question is a feasibility screen using standard methods. It is not a proposed publication novelty claim or a final topic substitution. Part 29 records the first fitted results, including negative comparisons. A later paper contribution still requires an explicit surviving gap and stronger evidence.
