# Part 1: evidence map

Research cutoff: 30 November 2026. Initial scoping review, not an exhaustive systematic review.

## Supplied document audit

Sagar, Abhinav, and Neeraj Kumar, 'Unmanned Fighter Aircraft (UFA)', International Journal of Electrical, Electronics and Computer Engineering 14(1&2), 83-85 (2025). Received 10 March; accepted 15 April 2025. All three PDF pages were extracted and visually inspected. Original preserved under 01_sources/original.

- PDF page 1 / printed 83: abstract, introduction, flight control, navigation, processing, communications, and start of related work. Broad benefit assertions are not supported by a comparative experiment. UAV, UCAV, remote piloting, and autonomous fighters are treated too interchangeably. A flight controller is not itself a magnetic sensor; a magnetometer can provide measurements to it.
- PDF page 2 / printed 84: related work, research gap, and suggestions. Identifies adaptive decision-making, sensor integration, learning, and collaboration. No reproducible algorithm, hardware implementation, dynamics model, quantitative baseline, test set, or demonstrated solution is given. Discussion mixes small-drone batteries/5G with jet aircraft without establishing applicability. A 5G reference does not establish aircraft communication coverage, latency, or availability.
- PDF page 3 / printed 85: general UAS conclusion and six references. Conclusion expands into agriculture, IoT, urban planning, and environmental monitoring rather than validating a fighter-aircraft contribution. References lack DOIs or stable retrieval links.

Initial exact-title searches for all six references found no independent bibliographic verification; hits largely led back to this PDF or unrelated material. Mark all six UNVERIFIED pending publisher/index checks. This is not proof of fabrication. Do not import these references into the eventual bibliography as established work.

Unverified: Brown & Ahmed (2018); Lee & Park (2020); Sharma & Gupta (2023); Smith & Taylor (2021); Wang & Singh (2022); Zhou, Wang & Li (2020), with titles and pagination retained in the extracted original. Check the purported IEEE journal reference against the actual issue contents in a later bibliographic audit.

Statements about autonomous precision strike, stealth as 'silent', lower costs, superior manoeuvrability, and reduced civilian harm need independent, appropriately scoped evidence. We will not treat them as demonstrated facts.

## Established literature to start from

P01. Katz et al., Reluplex: An Efficient SMT Solver for Verifying Deep Neural Networks (CAV 2017; arXiv:1702.01135v2). PDF downloaded, 31 pages. Abstract screened for this step; full method and appendix review pending. Contribution: formal checking of specified neural-network properties, evaluated on an ACAS Xu prototype. Limitation for our use: checking a network property does not establish complete aircraft safety. https://arxiv.org/abs/1702.01135

P02. Julian & Kochenderfer, Guaranteeing Safety for Neural Network-Based Aircraft Collision Avoidance Systems (DASC 2019; revised preprint 2020), DOI 10.1109/DASC43569.2019.9081748. PDF downloaded, 10 pages. Abstract screened; detailed methods review pending. Combines output bounding with reachability under bounded aircraft dynamics. Simulation alone covers finitely many cases; safety conclusions depend on dynamics and uncertainty assumptions. This supplies a non-weapon aviation safety precedent, not a fighter-combat solution. https://arxiv.org/abs/1912.07084

P03. Slagel et al., A Verification Framework for Runtime Assurance of Autonomous UAS (NASA NTRS 20240007986). PDF downloaded, 9 pages. Abstract/introduction and limitation passages inspected; full proof review pending. Formalises runtime assurance using PVS/Plaidypvs. Explicitly leaves industrial deployment difficulties outside scope (PDF p.1). Timing and trusted reversionary-control assumptions are material. https://ntrs.nasa.gov/citations/20240007986

P04. Sepulveda & Smith, Technology challenges of stealth unmanned combat aerial vehicles, The Aeronautical Journal 121(1243), 1261-1295 (2017), DOI 10.1017/aer.2017.53. Publisher metadata and abstract verified; full text not reviewed or archived this step. Relevant as historical context for design constraints and airworthiness; not evidence of present programme status. https://doi.org/10.1017/aer.2017.53

R01. EASA AI Roadmap and concept papers. The June 2026 announcement describes proposed Issue 03 issued for comment; do not label it an adopted final requirement. Current consolidation status requires a later check. Civil guidance is useful assurance context, not a military certification basis. https://www.easa.europa.eu/en/newsroom-and-events/news/easa-releases-latest-issue-its-concept-paper-artificial-intelligence-comment

R02. FAA Roadmap for AI Safety Assurance, Version I. An incremental assurance programme, not proof that unrestricted AI flight has been approved. https://www.faa.gov/aircraft/air_cert/step/roadmap_for_AI_safety_assurance

## Country/programme comparison: public facts only

| Country/programme | Publicly described technology | Evidence and maturity boundary |
|---|---|---|
| UK: StormShroud | TEKEVER AR3 platform with Leonardo BriteStorm electronic-warfare payload; ground-controlled and autonomous operation described publicly | RAF announced service introduction 2 May 2025. This is an uncrewed support platform, not proof of a fully autonomous fighter. Dstl identifies the platform/payload combination. [UK01, UK02] |
| UK: StormShroud collaboration | Incrementally tested multi-platform operation | September 2025 parliamentary answer said no collaboration with other ACP then. April 2026 RAF report describes multiple platforms operating simultaneously in December 2025. These are dated reports: simultaneous operation does not alone establish unrestricted distributed autonomy. [UK03, UK04] |
| UK: Storm Fighter | Autonomous jet CCA development programme announced July 2026 | Government speech and September 2026 parliamentary answer establish the programme name and intent; do not infer deployed aircraft or undisclosed autonomy software. [UK05, UK06] |
| USA: ACE/X-62A | AI algorithms tested on a modified F-16 | DARPA reports controlled flight-test demonstrations in 2023-24; these are evidence of a test capability, not general operational assurance. [US01] |
| USA: CCA | General Atomics YFQ-42A and Anduril YFQ-44A; autonomous flight and mission-system integration under test | Official June/July 2026 reports describe contracts and operator testing. Do not present earlier prototype-selection predictions as current outcomes. No unrestricted autonomy claim follows. [US02, US03] |
| Australia: MQ-28 Ghost Bat | Boeing modular uncrewed aircraft; autonomous flight and crewed-platform teaming | Boeing reports overseas autonomous flight tests in May 2026. Manufacturer evidence supports the reported milestone, not independently established fleet readiness. [AU01] |
| France + Italy, Sweden, Spain, Greece, Switzerland: nEUROn | Collaborative UCAV demonstrator; flight-control, low-observability, and integration research | Dassault identifies the six-country programme as a demonstrator. Not an operational fighter fleet; manufacturer's technical claims need appropriate attribution. [EU01] |
| Germany: Airbus uncrewed collaboration work | MARS autonomy integration on acquired Valkyrie aircraft described in May 2026 | Company describes integration and planned 2026 flights. The reviewed article does not establish completion of those flights. Earlier Wingman mockup announcements are not proof of a flying system. [DE01] |
| India: DRDO Autonomous Flying Wing Technology Demonstrator | Small turbofan, indigenous flight control/avionics; autonomous take-off, waypoint navigation, landing | PIB reports July 2022 maiden flight and December 2023 follow-on flight. Demonstrator evidence cannot establish operational Ghatak readiness. [IN01, IN02] |
| Türkiye: Baykar KIZILELMA | Turbofan uncrewed aircraft; autonomous flight functions and two-prototype formation demonstration | Baykar reports December 2025 formation flight. Attribute to manufacturer; no inference of general combat autonomy or independent safety certification. [TR01] |
| Japan/Italy: GCAP relationship | Wider future combat-air context | Separate from proof of an unmanned fighter. Dedicated primary-source review of uncrewed programmes still pending. |
| China: GJ-11 and related programmes | Candidate for later public-source comparison | Primary-source technical review not completed here. Do not infer algorithms, readiness, or autonomous decision authority from imagery. |
| Russia: S-70 | Candidate for later public-source comparison | No reviewed primary source sufficient for technical claims in this step; leave status unresolved. |

Source IDs and URLs are in 04_data/source_register.csv. Exact software, compute, safety architecture, and performance are often not disclosed. Missing public details are evidence gaps, not proof that a country lacks the technology.

## What we can conclude now

Autonomous aviation and collaborative-aircraft demonstrations already exist. The defensible research problem is not 'make an aircraft autonomous for the first time'. A promising direction is a narrowly bounded aviation-safety assurance problem whose assumptions and evaluation are explicit. This initial search has not established novelty for any proposed topic.
