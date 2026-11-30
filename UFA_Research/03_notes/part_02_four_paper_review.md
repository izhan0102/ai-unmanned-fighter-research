# Four additional documents: critical review

Reviewed 30 November 2026. This is an additional literature-review batch; it does not mean the previously planned full P01-P03 methods review has been completed. All 85 supplied PDF pages were extracted and read, including appendices/references; all pages were rendered and contact sheets visually checked. Key P05 results tables and instrument diagrams were additionally inspected at page size. Reference lists were inspected, not exhaustively validated.

The user's broader subject remains AI-driven unmanned fighter aircraft development and its limitations. These four sources principally inform human factors, civil airspace integration, and legal/ethical context. None supplies a validated end-to-end fighter design, verified combat autonomy, or an experimentally demonstrated general solution to that broader problem. Relevance to a fighter requires a separately justified transfer argument. This review provides literature analysis, not a fighter development blueprint.

## P05: FPV displays, operator workload, and situational awareness

Stephenson, R., Jr.; Truong, D.; Pan, B.D. (2026). A Systems Perspective on Enhancing Operator Workload and Situational Awareness in Small Unmanned Aircraft Systems Through First-Person View Integration. Systems 14, 167. DOI: https://doi.org/10.3390/systems14020167. Supplied file: systems-14-00167-v2.pdf. 32 pages; published 4 February 2026; CC BY. The filename identifies v2 but no version comparison was performed.

### Question and method

Does the visual interface change subjective workload and perception-level situational awareness during a short small-drone task? A between-groups study used 24 adults, eight each in VLOS, a 21-inch monitor, and FPV-goggle conditions (pp.11-15). Twenty were university students and four Navy helicopter-squadron members; only seven held a Part 107 remote pilot certificate. Eligibility is not equivalent to certification or expert operational proficiency.

Participants manually flew a DJI Inspire 1 quadcopter through a controlled outdoor course after familiarisation. Source video was 720p at 60 fps; both displays were described as 1920 x 1080 at 60 Hz (p.12). A display's pixel count does not create additional source-image detail. Flight duration averaged 83.96 seconds (range 33-142). Balloons were mentioned as possible hazards but none was released (p.13). The reported outcome measures were weighted NASA-TLX and a 35-point post-flight obstacle-recall test for Level 1 SA. The study did not directly measure higher-level comprehension/projection, eye movements, or fighter supervision.

### Reported results

| Outcome | VLOS mean (SD) | Monitor mean (SD) | Goggles mean (SD) | Omnibus result including all participants |
|---|---|---|---|---|
| Weighted NASA-TLX | 59.08 (10.94) | 57.04 (12.05) | 56.02 (19.18) | F(2,21)=0.092; p=.912 |
| SA recall, out of 35 | 14.75 (7.48) | 12.13 (4.19) | 13.88 (4.52) | F(2,21)=0.457; p=.640 |

Source: Table 3, p.15, and results pp.16-17. These are reported aggregate values, not our measurements. No statistically significant differences were detected. This does not establish equivalence, absence of meaningful effects, or BVLOS safety. The authors' sensitivity analysis says the sample had 80% power at alpha .05 only for a large effect, f=.68 (p.18). Sensitivity analysis is not an equivalence test or a confidence bound excluding all large effects.

A secondary ASRS analysis reports 257 usable UAS event reports and 143 citing SA as a contributing/causal factor (55.6%; pp.18-20). Those are selected voluntary reports, not all flights, and cannot estimate accident probability or establish causation. Its data end in September 2022 despite publication in 2026.

### Limitations and integrity checks

- Short, static, structured course; no unexpected moving obstacle deployed; no measured link-delay manipulation. Results do not establish performance during prolonged supervision, emergencies, degraded video, complex airspace, or combat (pp.25-27).
- Recall depends on memory and prior exposure as well as perception. Attention compensation and tunnel vision are offered as explanations, not directly observed mechanisms (pp.23-26).
- Table 4 prints eta squared .09 while prose says .009; its sums of squares give 38.903/4467.509 = .008708. The latter supports the prose, but this is an arithmetic check of published values, not a raw-data reanalysis (p.16).
- Table 5 prints between-group SS 25.583 and mean square 14.292 with df=2. Those do not agree: 25.583/2=12.7915. The printed total minus within SS is 28.583; that alternative is consistent with the reported mean square/F. Preserve the discrepancy and seek correction/raw data (p.17).
- The outlier-removed SA prose reports F(2,21), whereas Table 6 gives residual df=19, consistent with N=22 after two exclusions. Its heading mentions a single outlier, but the text describes two sequential exclusions (pp.17-18). Exclusion rules and sensitivity need scrutiny.
- ASRS filtering totals need reconciliation: the narrative gives 754 search hits, 27 incomplete removals, 257 usable UAS cases, and 497 remaining manned-aircraft reports. These do not form a consistent mutually exclusive accounting (p.18). Location counts also shift: 161 undisclosed plus 95 disclosed is 256 rather than 257 (p.22).
- Table 1 cites Cummings & Guerlain [34], but reference 34 is Cummings & Mitchell. Its autonomous-avoidance row cites [37], which is a right-of-way regulation, not an autonomy-performance benchmark (pp.10,31). Do not inherit the broad claim that autonomy outperforms humans from this table.
- Individual data are available only on request owing to privacy (p.28). We have not obtained them, reproduced analyses, or contacted authors.

Use: evidence that display modality alone did not produce a detected difference in this small, specific experiment, plus a useful example of human-factor measurement. Do not use it to claim FPV solves situational awareness or is proven equivalent to VLOS.

Research lead: in a benign simulated remote-aviation study, investigate whether interface effects depend on task duration, information delay, or unexpected events, using objective performance and SA measures alongside workload. This is a candidate question requiring prior-art review, not an established new solution.

## P06: UAF participation in FAA/NASA traffic-management flight campaigns

Hatfield, M.; Cahill, C.; Webley, P.; Garron, J.; Beltran, R. (2020). Integration of Unmanned Aircraft Systems into the National Airspace System-Efforts by the University of Alaska to Support the FAA/NASA UAS Traffic Management Program. Remote Sensing 12, 3112. DOI: https://doi.org/10.3390/rs12193112. Supplied file: remotesensing-12-03112.pdf. 26 pages; technical note; CC BY.

### Question and method

Reports UAF/ACUASI experience integrating small UAS with prototype UTM services during TCL1-3 campaigns, largely 2016-2018. It is an engineering field-campaign account, not a randomised study, an AI training paper, or a modern fighter evaluation. Table 1 (p.6) identifies vehicle types and campaigns. Equipment included small fixed-wing/rotary-wing aircraft, ground stations, USS software, communications infrastructure, and navigation/detection sensors. All aircraft in the campaign summary were under 55 lb; detailed text also discusses planned tests on other assets. Do not imply every planned asset flew.

### Demonstrated versus incomplete

- TCL1: four UAF aircraft simultaneously, contributing to a 24-aircraft national simultaneous event; a later time window only achieved two local launches owing to link/network issues (p.15). Simultaneous tracking is not autonomous swarm decision-making.
- TCL2: reports four-five simultaneous aircraft, initial navigation/detection integration and parachute demonstrations (pp.15-16). Three reported parachute tests succeeded; this small count is not a reliability qualification.
- TCL3: reports remote automatic landings and traffic-information integration. The authors clarify that the 'BVLOS' remote landing/take-off scenarios retained safety spotters and were conducted as enhanced VLOS (p.18). Do not erase this qualifier.
- Some ADS-B-driven automatic avoidance demonstrations occurred after the formal TCL3 campaign (pp.14,17,20), rather than being completed within it.
- Fully automatic radar-commanded separation remained a reach goal; radar ingestion/display and warning generation are distinct from completing an automatic response chain (pp.17,20-21).
- SeaHunter availability prevented its planned communications test (p.12). Public-portal usability work was not completed due to schedule/asset changes (p.13). Several integrated scenarios were modified by weather, networking, and personnel constraints (pp.14,18).

### Concrete limitations and assessment

The report documents 1-1.5 hours of daily network setup and a dedicated communications engineer (p.20), prototype software/interface changes, delayed data-management requirements, variable internet connectivity, weather disruption, and increased workload at a central UTM coordination point (pp.18-20). One UTM coordinator did not replace all aircraft pilots; multiple flight crews were still present. No universal operator-to-aircraft ratio can be inferred.

The authors explicitly did not analyse ADS-B link reliability (p.20). The report does not supply a comprehensive statistical failure-rate argument, public raw flight-log archive, or a controlled baseline comparison establishing general safety. Sensor/platform integration progress is not evidence of arbitrary-weather or infrastructure-independent operation.

Historical claims require careful handling: campaign dates vary between the early narrative/Table 1 and the April 2016 event described in results; use event-specific statements and flag the discrepancy. The p.20 statement that ADS-B use was discontinued/replaced by Remote ID is overly broad. FAA's Remote ID final-rule summary distinguishes ADS-B Out restrictions/exceptions and prohibits using ADS-B Out to fulfil Remote ID requirements. It does not establish that Remote ID replaces the traffic-separation function of ADS-B. See V01 in the verification register.

Likewise, the paper's broad satellite-bandwidth and update-interval descriptions (pp.21-22) should be tied to the system class and period described, not copied as a universal 2026 technology limit.

Use: strong contextual evidence of actual integration bottlenecks and the difference between component demonstrations and a fully working operational system. It does not validate fighter hardware/software choices. Research lead: reproducible measurement of civil UAS integration burden, interface compatibility, and operator workload, with actual logs and explicit task definitions.

## P07: identifying UAS/AAM human-factors research

Kaliardos, B.; Holbrook, J.; Hobbs, A. (2024). Identifying Human Factors (HF) Research for Unmanned Aircraft Systems (UAS) and Advanced Air Mobility (AAM). 19-slide DASC presentation, 29 September-3 October 2024, San Diego. NASA NTRS 20240011453: https://ntrs.nasa.gov/citations/20240011453. Supplied file: DASC 2024  UAS AAM Human Factors.pdf.

The embedded PDF metadata misleadingly names 'Introduction to Air Traffic Control and Air Traffic Management' and a different author. Use the visible title slide and corroborating NASA record, not stale file metadata. NASA classifies this particular object as a presentation. A separately indexed companion conference paper exists at NTRS 20240008633; it was discovered, not read as part of the four supplied documents.

### Method and contribution

This is a conceptual research agenda. It identifies questions arising specifically from UAS/AAM characteristics where existing guidance and existing research are insufficient (slide 4). It explicitly says its examples are neither exhaustive, prescriptive, nor prioritised. No experimental participants, numerical outcomes, performance thresholds, implemented solution, or comparative effectiveness study is presented.

Eight topic groups (slides 7-17):

1. Sustained low-altitude operation: response time, traffic/terrain information, and local weather.
2. Loss of natural sensing: remote pilots lack direct collocation with the aircraft environment.
3. Novel aircraft: changed control, energy-management, and flight characteristics.
4. Novel operations: varied aircraft, automation, tasks, and operating contexts.
5. Link management/lost link: monitoring, alerts, degraded-link understanding, and responsibilities.
6. Link performance: the human's information needs depend on automation and task; voice relay also raises delay issues.
7. Distributed pilot teams: authority transfers and multiple-aircraft supervision depend on roles, procedures, and automation, not just a vehicle count.
8. Increased automation: changes to errors, engagement, training, knowledge, control authority, predictability, and verification of functions previously performed by humans.

Use: a credible framework for organising research questions and specifying who does what. It does not demonstrate that any listed problem is unsolved everywhere, identify a unique fighter gap, or give a validated operator ratio. Its civil UAS/AAM scope must be preserved.

Research lead: evaluate whether people can correctly identify automation state, responsibility, and information age in a benign remote-operation scenario. Before experiments, review the companion paper and existing human-factors standards; do not assume a topic is novel because the slide names it.

## P08: legal and ethical implications of military autonomous drones

Konert, A.; Balcerzak, T. Military autonomous drones (UAVs) - from fantasy to reality. Legal and Ethical implications. Transportation Research Procedia 59, 292-299. DOI: https://doi.org/10.1016/j.trpro.2021.11.121. Supplied file: 1-s2.0-S2352146521008838-main.pdf. 8 PDF pages; proceedings of INAIR 2021. The PDF prints volume year 2021 and copyright 2022; preserve both rather than silently resolving the discrepancy. CC BY-NC-ND. Publisher DOI retrieval failed in this review; bibliographic details here come from the supplied PDF.

### Method and argument

A narrative legal/ethical discussion drawing on literature, policy definitions, journalism, and human-rights material. It contrasts automation/autonomy, describes accountability concerns, and discusses human-machine partnership. It separates armed-conflict and law-enforcement contexts (PDF pp.6-7, printed 297-298). It does not implement an ethical decision system, test a target-discrimination model, establish aircraft performance, or experimentally compare humans and machines.

### Important claims to qualify

- The claim that technology is largely ready and political will is the limiting factor (PDF p.2) is not supported by an end-to-end technical demonstration in this paper.
- Its 'first autonomous attack on humans' claim cites journalism about Libya (p.3). The primary UN report was located, but access returned 403; the incident's exact autonomy, outcome, and claimed priority are therefore UNVERIFIED in this review.
- Assertions that a human operator is always aware, or necessarily assumes all responsibility, are not established merely by human involvement (pp.4-5). P05/P07 provide reasons to investigate awareness rather than assume it. Current UN material says responsibility cannot be transferred to machines, while responsibility of States and individuals remains subject to applicable law; it does not assign every case solely to the operator (V02).
- Predictions that future robots will be more ethical or eliminate emotion-driven wrongdoing are arguments, not measured results (pp.4-7). Lack of emotion is not a demonstrated guarantee of lawful conduct.
- Historical assertions that no approved autonomous systems are operational cannot be treated as current programme facts without definitions and fresh verification. The text itself combines broad readiness statements with cautions about missing capabilities.
- The paper's legal discussion is an entry point, not a complete/current legal analysis. Context, definitions, jurisdiction, and applicable law matter. Contemporary UN/ICRC sources were checked for conceptual caution; they do not verify every proposition in this proceedings paper.
- Soldier/ground-robot cost figures (p.4) do not establish unmanned-fighter lifecycle savings. Removal of pilot physiology does not remove airframe, propulsion, actuator, or thermal limits.

Use: historical motivation for explicit definitions, human responsibility, and evidentiary caution. Do not use as proof of technological readiness, universal legal conclusions, lower fighter costs, or an implementable ethical-autonomy solution.

Research lead: literature-based traceability of who has authority and responsibility at each stage, and what evidence supports claimed human oversight. This review does not develop targeting or weapon-employment solutions.

## What these sources add to the project

| Finding | Evidence strength | Implication for later research |
|---|---|---|
| No display effect detected in a short experiment | Limited empirical; N=24; reporting issues | Define task/domain and measure uncertainty; do not declare equivalence. |
| Multi-component integration is costly in time and personnel | Field observations from one historical campaign | Account for interfaces, supporting infrastructure and staff, not just onboard AI. |
| Human involvement is conditional on information, roles and workload | Empirical context plus expert agenda | Make oversight a measurable requirement rather than a slogan. |
| Autonomous flight and autonomous use of force are distinct | Definitions/context; contemporary ICRC corroboration | Specify exactly which function has autonomy; avoid treating all drones as autonomous weapons. |
| The four documents do not supply a complete fighter design | Direct scope assessment | Broader development claims remain unsupported by this batch. |

Candidate questions to add to the backlog: human understanding of automation state; workload under delayed information; authority handover clarity; reproducible integration effort; dataset/reporting bias; and evidence-backed claims of technology maturity. These are literature-review leads, not proven novel contributions or established solutions.

## Next focused reading

Read the P07 companion paper, check P05 corrections/raw-data availability and its key reference mismatches, and identify newer civil integration evidence before claiming any 2020 limitation remains unresolved. Continue methods-level review of P01-P03 separately. No new experiment, aircraft design, safety claim, or novelty claim was generated in this batch.
