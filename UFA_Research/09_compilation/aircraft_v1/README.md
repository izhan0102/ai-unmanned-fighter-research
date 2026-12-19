# AI and Unmanned Fighter Aircraft
## What Nine Flight Reports Establish

Muhammad Izhan · Independent researcher · Bengaluru, India · 19 December 2026

[Read the paper](Preprint.pdf) | [Download the paper, editable sources and replay files](Aircraft-study.zip) | [Inspect the nine reports and coding decisions](reports.json)

This study asks when a reader can establish that an uncrewed aircraft actually flew under AI control. It is an analysis of public reporting, engineering evidence and measurement. The paper includes five figures, a platform comparison, an offline interval checker and two examples using publicly released UAV data. No fighter design, flight test, aircraft simulation or readiness estimate is claimed.

### What the records support

Four of nine reports describe an uncrewed platform carrying out an automated flight function. One of those four explicitly attributes flight control to AI. No selected report specifies how long that function held control. This is a finding about these documents, not a count of capable aircraft. The study uses a purposive sample and one coding process. There is no claim of world priority.

See the [study notes](../../03_notes/part_92_aircraft_evidence.md) for search scope, sources, sensitivity to definitions and limitations. The [earlier telemetry manuscript](../paper_v1/README.md) remains a distinct supporting study. The two manuscripts overlap in their telemetry analyses. Disclose that overlap to editors and avoid duplicate publication of the same results.

### Manuscripts

[Named preprint](Preprint.pdf) · [Anonymous](Anonymous.pdf) · [IEEE conference](IEEE.pdf) · [ACM manuscript](ACM.pdf) · [Springer LNCS](Springer.pdf) · [Elsevier preprint](Elsevier.pdf)

The author line is independent. The author note gives student status at RNS Institute of Technology without implying institutional support. The anonymous PDF omits names and the repository address. Since a public version exists, title searches can still identify the author. The full archive is not anonymous.

### Reproduce the calculations

Extract the ZIP and work inside a copy. The following commands use Python 3.10 or later and only the standard library. The first two regenerate results.json and example_records.json respectively. The final command checks the example records as external input.

```text
python -I -S audit.py
python -I -S check_intervals.py
python -I -S check_intervals.py example_records.json
```

All examples in illustrations.json and example_records.json are invented. Times in the compact illustrations are minutes. The interval checker uses integer seconds. An input record describes one half-open interval. State must be active, inactive or unknown. Test, aircraft and function identify an observation window. Use a different test ID for a new version or clock. The checker rejects unmarked gaps and overlaps and does not merge distinct histories. A valid record need not be truthful. The checker cannot verify the underlying aircraft or software.

To rebuild the charts install NumPy and Matplotlib, then run figures.py. The LaTeX wrappers and references are included. Run formats.py and sources.py only if regenerating those files. Use Tectonic with the desired entry point, for example `tectonic Preprint.tex`. Each edition uses body.tex, refs.tex and the five figure PDFs. The six templates do not imply publisher acceptance or compliance with a specific call.

### Data provenance

The three files in inputs are unchanged copies from repository commit 7f49ac2. The original source paths are listed in the study notes. results.json binds them by SHA-256. These are derived research data. The replay does not train models, parse aircraft logs or rerun the literature search. The archive excludes original third-party papers and raw recordings.

Review the draft, affiliations, overlapping material and disclosure of automated assistance before any submission. No submission has been made.
