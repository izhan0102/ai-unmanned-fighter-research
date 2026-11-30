# Research protocol

1. Define the function, operating domain, and exact failure condition before proposing a solution.
2. Trace the claim to a primary paper, official test report, or authoritative programme statement. Separate event date, publication date, and access date.
3. Read methods, assumptions, evaluation, and limitations before treating a paper as supporting a technical claim. Abstract-only sources are discovery leads.
4. Write a proposed contribution as a falsifiable hypothesis. Search for existing solutions before claiming novelty.
5. For non-weapon safety studies, specify a public model or dataset, measurable baseline, candidate method, physical constraints, uncertainty bounds, metrics, and rejection criteria.
6. Account for model validity, sensor error, processing delay, actuator limitations, finite power, thermal behaviour, and failure independence wherever relevant. A theoretical bound is conditional on its assumptions.
7. Record dataset provenance and licence, versions, random seeds, configuration, units, environment, and hashes. Preserve unsuccessful runs. Keep simulation output distinct from physical measurements.
8. Require an appropriate uncertainty analysis and independent evaluation. Average accuracy is not a safety guarantee. Zero observed failures is not zero failure probability.
9. Compile only after evidence review. A simulation study cannot establish certification or field performance.

Claim ledger fields: claim ID; exact claim; source ID; page/section; evidence type; assumptions; confidence; competing evidence; unresolved questions; last checked.

Experiment record fields: hypothesis; baseline; data/model provenance; configuration; hardware/software versions; parameters and units; seeds; outputs; failure cases; uncertainty; interpretation; reproducibility command.

Figure record fields: figure ID; source data; generation script; axes/units; uncertainty; caption; licence/credit; generated date. AI-generated images cannot serve as evidence of an aircraft or result.

Paper gate: one narrow problem, demonstrated prior-art gap, implementable method within a benign aviation setting, defensible physical assumptions, comparison with existing methods, measured trade-offs, reproducibility, and candid limitations.
