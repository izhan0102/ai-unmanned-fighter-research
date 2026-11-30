# Limitations and candidate research topics

These are an initial research agenda, not a claim that all listed capabilities are absent worldwide. Evidence level: D = directly supported by reviewed paper/official material; Q = engineering question requiring dedicated literature review. All proposed investigations below use benign aviation safety settings, not fighter combat functions.

| ID | Limitation / evidence level | Candidate research question | What a defensible study must establish |
|---|---|---|---|
| T01 | Finite tests do not prove all-case safety (D, P02) | How much safety evidence can simulation provide, and what remains unproven? | Define model/domain, baseline coverage, confidence intervals and formal properties; report uncovered cases. |
| T02 | Verification is conditional on model assumptions (D, P02) | How sensitive is an aviation safety claim to uncertainty bounds? | Source the bounds, vary assumptions systematically, show when conclusions cease to hold. |
| T03 | A verified AI component is not a verified aircraft (D, P01-P03) | Which interface assumptions are missing from a component safety argument? | Trace assumptions across sensing, computation, and actuation; separate proof from empirical evidence. |
| T04 | Runtime assurance has industrial implementation gaps (D, P03 p.1) | What evidence is needed to justify a runtime safety monitor in a benign aircraft benchmark? | Audit timing, monitor failure, trusted fallback and model validity; no claim of complete aircraft certification. |
| T05 | Delay and sampling assumptions matter (D, P03) | How should timing uncertainty be represented in a safety assurance case? | Measure latency distribution and justify bounds; retain worst-case evidence and missed-deadline logs. |
| T06 | Sensor error affects safety conclusions (D, P02) | Are reported uncertainty bounds calibrated on independent civil-aviation data? | Document dataset provenance, ground truth limits, coverage and out-of-distribution cases. |
| T07 | Simulation-to-reality validity is unresolved for any new study (Q) | What evidence makes a selected simulator credible for the intended safety question? | Compare with public flight/bench data; state mismatch and restrict the domain accordingly. |
| T08 | Bounded power, memory and thermal resources (Q) | Do safety-monitor execution claims survive realistic resource limits? | Use public hardware measurements, units, ambient conditions and uncertainty; no invented aircraft budget. |
| T09 | Removing a pilot does not remove structural/aerodynamic limits (Q) | Which physical assumptions in autonomy literature are actually supported? | Source models and their valid envelopes; distinguish point-mass abstractions from validated flight physics. |
| T10 | Loss of human communication creates oversight questions (Q) | What safety and accountability requirements apply during a communication interruption? | Study civil contingency policy and evidence requirements; do not develop contested-environment mission autonomy. |
| T11 | Human authority and automation mode may be misunderstood (Q; assurance context R01) | How well do people understand alerts and responsibility in a simulated civil task? | Ethics-appropriate user study, workload/mode-confusion measures, protocol and uncertainty; no invented participants. |
| T12 | Training data may miss rare conditions (Q) | How can a dataset audit expose gaps before a safety claim is made? | Record operational domain, class/condition coverage, leakage checks and held-out conditions. |
| T13 | Updates may invalidate earlier evidence (Q; R01/R02 context) | What safety evidence must be revisited after a frozen model changes? | Versioned datasets, regression evidence, change impact and clear approval assumptions. |
| T14 | Multiple components can share failure causes (Q) | Are independence assumptions in safety analyses justified? | Identify shared sensors/power/software and test the safety argument against common-cause faults in a benign model. |
| T15 | Operational cost/reliability claims often lack comparable denominators (Q; supplied PDF) | Can public lifecycle claims be compared fairly? | Define acquisition vs lifecycle cost, price year, utilisation and maintenance assumptions; retain unknowns. |
| T16 | Public programme announcements do not expose full readiness (D, country map) | How can a literature review separate demonstrated capability from plans and promotional claims? | Use dated milestone ledger, official/manufacturer distinction and explicit unknowns; avoid speculative rankings. |
| T17 | Collision avoidance in shared airspace needs its own assurance (D, P01/P02) | Which existing safety results transfer to a chosen civilian benchmark? | Review model assumptions and applicable evidence before experiments; no tactical formation optimisation. |
| T18 | No novelty established for any candidate (D, search scope) | Is there a narrow unresolved question after forward/backward citation review? | Search current papers and relevant baselines; reject a topic already answered under the same assumptions. |

## Combat-related limitations in the supplied PDF

The PDF discusses adaptive combat decision-making, target prioritisation, tactical manoeuvres, online combat learning, sensor fusion for engagement and collaborative combat. These can be described and critically assessed at a high level, but this project will not develop solutions improving autonomous targeting, weapon use, combat manoeuvring, electronic attack, or combat effectiveness. Stealth/propulsion/airframe optimisation for a fighter is likewise outside the solution-development scope. Physics and hardware constraints can still be reviewed as limitations and evidence requirements.

## Recommended sequence: research in parts

Part 1 (this folder): audit supplied paper; initial source map; dated country overview; candidate topic inventory. Complete as scoping work; not exhaustive.

Part 2: read P01-P03 methods and limitations in depth, check newer citing papers, and narrow to one safety assurance question. Produce page/section evidence cards, comparison table, and a novelty assessment. Suggested starting question: how timing and model-assumption uncertainty affect the credibility of runtime-assurance evidence in a public, non-weapon aviation benchmark. This is a candidate, not a new contribution yet.

Part 3: agree a precise research question and feasible study; inventory public models/data and licences; determine access to computing/hardware. Define baselines and falsification criteria before choosing a method.

Part 4: document physical assumptions, implementation feasibility and resources for the chosen benign study. Use evidence-backed values or explicitly labelled hypothetical values only.

Part 5: implement and validate the chosen study; preserve configurations and raw outputs. No fighter-controller development.

Part 6: robustness, ablations, uncertainty, negative results and independent reproduction. A failed hypothesis remains valid research evidence.

Part 7: produce plots and tables from saved data; audit every caption and claim.

Part 8: help the user assemble their own paper outline and reference library, with contribution and limitations tied to evidence. Do not draft the paper for them.
