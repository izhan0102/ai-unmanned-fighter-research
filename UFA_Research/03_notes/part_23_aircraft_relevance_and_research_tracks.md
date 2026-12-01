# Part 23 — Keep the aircraft goal visible without overstating this component

Date: 1 December 2026. The broader motivation remains unmanned aircraft, including the user's interest in jets. Current implementation is offline fictional metadata interpretation, not an aircraft design or control system. Technical development here is restricted to unarmed aviation; autonomous combat, targeting, weapon use and combat optimization are outside this archive's implementation scope.

## What this experiment contributes to the aircraft question

An aviation instruction interface must distinguish the requested value from a historical value, a negated request or quoted text. Our frozen experiment shows that source occurrence and correct conversion can both hold while the selected meaning is wrong. This is a concrete reason to avoid treating a language-generated record as an authorized aircraft command. It does not establish a flight-safety benefit, and these cases are not specific to jets.

The current experimental height is a requested metadata value. It is not an observed aircraft height, a feasible altitude or a controller setpoint. AGL and MSL are retained as distinct labels; we have not implemented conversion between them or supplied terrain, geoid or sensor data. Unit conversion alone does not resolve a reference-frame problem.

## Traceable system questions

The following is an evidence-gap map, not an implemented aircraft architecture. P27, especially PDF pages 7–8 and 11–12, motivates distinguishing inputs, monitored properties, integration and independent evidence. The public report is a preliminary source, not certification of our work.

| Aircraft research area | Current evidence | Missing evidence before an aircraft claim |
|---|---|---|
| Human instruction interface | Offline output contracts, ambiguity/negation failures and known parser coverage | Representative operator requirements, usable clarification and independently justified interpretation |
| Physical quantities and reference frames | Literal units and exact arithmetic; AGL/MSL labels | Civil reference-aircraft data, sensor/terrain uncertainty and justified frame semantics |
| Airframe, propulsion and energy | No aircraft model or measured performance | Public unarmed reference-system sources and validated assumptions; no invented mass, thrust or endurance |
| Navigation/state estimation | Not implemented | Evidence about state, uncertainty and environment from an appropriate unarmed reference system |
| Flight control and dynamics | Not implemented | Separate non-combat educational validation; text checking cannot substitute for dynamics evidence |
| Computing and communication | Earlier measured local LLM latency/memory; current offline checker timing | Representative hardware/workload, communication assumptions and justified deadlines; no inference from laptop means to airborne worst cases |
| Integration, authority and fallback | Outputs only saved/scored; no downstream action | Explicit interface ownership and independently justified failure response; checker agreement is not operational authorization |
| Whole-system validation | Frozen software fixtures with shared authorship | Separate systems evidence, appropriate civil simulation and independently supported limitations |

## Research tracks and decision

Track A is the bounded software study. The source-span extension fails its promotion criterion; I retain it as a negative ablation and stop treating software tweaks as progress toward an entire jet. The older complete recognizer remains a restricted-language reference, not a solved autonomy system.

Track B must establish a sourced, non-weapon aircraft systems problem before another simulator or model experiment. First choose a public civil/unarmed reference platform and one measurable limitation, then record what is known, what is assumed, and what remains unavailable. Aircraft performance numbers must come from primary sources or explicitly labelled calculations with applicable assumptions. A broad paper claiming to overcome all unmanned-fighter limitations is unsupported by this archive.

The immediate next research decision is whether to retain the negative software finding as one chapter of a broader review, or select a distinct, bounded unarmed aircraft problem for an experimental paper. This batch does not select an unverified aircraft design or manufacture a discovery. Compilation remains deferred until the paper's actual claim matches its evidence.
