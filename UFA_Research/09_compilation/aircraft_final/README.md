# Assessing AI Control in Unmanned Fighter Jet Trials: What Can Flight Records Establish?

[Final paper](Preprint.pdf) · [Review record](REVIEW.md) · [Anonymous PDF](Anonymous.pdf) · [IEEE](IEEE.pdf) · [ACM](ACM.pdf) · [Springer](Springer.pdf) · [Elsevier](Elsevier.pdf)

Muhammad Izhan, independent research. This is one paper in six layouts. The manuscript consolidates the public evidence register and the mathematical window-selection study. Earlier versions preserve the research history. The anonymous PDF omits author details. This repository and its ZIP identify the author. These layouts do not imply submission or publication.

## Reading the evidence

- Sections 1–2 address the fighter claim directly. reports.json, report_search.json and report_references.json document the inherited coding, selection and source checks. See REVIEW.md for the separate YFQ-42A update.
- Sections 3–6 cover related work, proofs, worked examples and limits of the algorithms. The 180-bin illustration is hypothetical.
- Sections 7–8 distinguish the earlier invertible release rule from the corrected comparison. **Use audit.csv and audit.json for the revised experiment.** inverse.csv quantifies leakage. binary_checks.csv records a separate formulation. The [revision plan](https://github.com/izhan0102/ai-unmanned-fighter-research/blob/1c12c9c99dcafbdca80538731bfc9e8f1dba2aa4/UFA_Research/09_compilation/aircraft_final/review_plan.md) precedes this reanalysis of known observations.
- Geometry minimises the number of bins in exactly one of the two windows. besttie is the most favourable worst width among geometric minimisers. opt is the unconstrained minimax choice from the menu. Suffix actual uses the unperturbed hidden answer. File indices start at zero. SEAD denotes UAV-SEAD.
- No aircraft control duration is estimated from message intervals. Do not interpret earlier benchmark widths as the ambiguity remaining after a knowledgeable reader reverses the old mask.

## Reproduce the tables

From this directory, using 64-bit Python 3.13.14 with NumPy 2.4.4 and SciPy 1.17.1 on Windows, run

    python -m pip install numpy==2.4.4 scipy==1.17.1
    python -X utf8 verify.py
    python -X utf8 check_claims.py

The verifier copies code and three inputs into temporary storage and runs audit.py, validate.py, benchmark.py, followup.py, transfer.py and batch_study.py. It compares the regenerated tables and numerical outputs with archived values. It excludes machine information and performance measurements. Run without optimisation so assertions remain active. Running the six scripts directly replaces outputs including timings. Timings are machine dependent.

- windows.py and certificates.py contain the integer algorithms and witness construction.
- protocol.md and followup.md describe the initial design and later choices. The [transfer protocol](https://github.com/izhan0102/ai-unmanned-fighter-research/blob/9f3c64e81759d1699fd91eb2d9eb9a3ddc9a032a/UFA_Research/09_compilation/aircraft_v3/transfer_protocol.md) was committed before extracting the second set of outcomes. The initial study was exploratory.
- small.csv records correctness tests. files.csv, candidates.csv, attainment.json and secondary.csv cover ALFA. transfer.csv covers UAV-SEAD. batch.csv and failure_family.csv cover joint choices. timing.csv and direct_timing.csv record the original comparisons.
- literature.json records targeted searches. refs.tex links to sources. Priority and independent proof review remain open.

## Data and build

gap_records.json contains derived intervals from [ALFA v1](https://doi.org/10.1184/R1/12707963.v1), Keipour, Mousaei and Scherer, file 24095870. reports.json preserves the earlier evidence register.

transfer_inputs.json contains derived reference medians and indicator strings from [UAV-SEAD](https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset/tree/774a336a1d1d06b248927a35c2ea1f6869e9e1a4), Aykut Kabaoglu and Sanem Sariel, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). SHA-256 identities refer to the original recordings. Optional extract.py requires the full repository, 04_data/external_recording_execution_v1_0/content_admission.json, pyulog 1.4.0, NumPy 2.2.6 and the eligible ULog files stored as SHA256.ulg under .local_runtime/external_recording_experiment_v1_0 at the repository root. The numerical replay uses the included derived inputs.

The five figures are included in vector and raster formats. To redraw them run review_figures.py with Python 3.14, Matplotlib 3.11.2 and NumPy 2.5.5. To rebuild the paper run formats.py and then tectonic Preprint.tex (Tectonic 0.17.0). Substitute another wrapper name for other layouts. Edit body.tex and refs.tex for shared content, formats.py for titles and abstracts.
