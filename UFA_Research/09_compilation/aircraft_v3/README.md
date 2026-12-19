# Which Flight Log Window Should We Request?

[Read the paper](Preprint.pdf) · [Anonymous](Anonymous.pdf) · [IEEE](IEEE.pdf) · [ACM](ACM.pdf) · [Springer](Springer.pdf) · [Elsevier](Elsevier.pdf)

I ask which additional interval count an analyst should request when the full record is unavailable. Section 4 derives a single-request guarantee. Section 5 solves a restricted batch problem and shows two ways a simpler approach fails. Section 7 reports the numerical tests, including a negative transfer result.

The observed data are UAV timing records under simulated disclosure rules. No aircraft authority trace is inferred. The prior 23-report study and this revision share background and ALFA inputs. They should be disclosed as related versions. The PDFs contain the same study in different layouts. Check individual venue requirements before submission. Only the anonymous PDF omits identifying author details. The package and public repository identify the author.

## Reproduce the tables

From this directory, using 64-bit Python 3.13.14 with NumPy 2.4.4 and SciPy 1.17.1 on Windows, run

    python -m pip install numpy==2.4.4 scipy==1.17.1
    python -X utf8 verify.py

The verifier copies code and two inputs into temporary storage and runs benchmark.py, followup.py, transfer.py and batch_study.py. It compares the regenerated tables and numerical outputs with archived values. It excludes machine information and performance measurements. Run without optimisation so assertions remain active. Running the four scripts directly replaces outputs including timings. Timings are machine dependent.

- windows.py and certificates.py contain the integer algorithms and witness construction.
- protocol.md and followup.md describe the initial design and later choices. The [transfer protocol](https://github.com/izhan0102/ai-unmanned-fighter-research/blob/9f3c64e81759d1699fd91eb2d9eb9a3ddc9a032a/UFA_Research/09_compilation/aircraft_v3/transfer_protocol.md) was committed before extracting the second set of outcomes. The initial study was exploratory.
- small.csv records correctness tests. files.csv, candidates.csv, attainment.json and secondary.csv cover ALFA. transfer.csv covers UAV-SEAD. batch.csv and failure_family.csv cover joint choices. timing.csv and direct_timing.csv record the original comparisons.
- literature.json records targeted searches. refs.tex links to sources. Priority and independent proof review remain open.

## Data and build

gap_records.json contains derived intervals from [ALFA v1](https://doi.org/10.1184/R1/12707963.v1), Keipour, Mousaei and Scherer, file 24095870. reports.json preserves the earlier evidence register.

transfer_inputs.json contains derived reference medians and indicator strings from [UAV-SEAD](https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset/tree/774a336a1d1d06b248927a35c2ea1f6869e9e1a4), Aykut Kabaoglu and Sanem Sariel, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). SHA-256 identities refer to the original recordings. Optional extract.py requires the full repository, 04_data/external_recording_execution_v1_0/content_admission.json, pyulog 1.4.0, NumPy 2.2.6 and the eligible ULog files stored as SHA256.ulg under .local_runtime/external_recording_experiment_v1_0 at the repository root. The numerical replay uses the included derived inputs.

The four figures are included in vector and raster formats. To redraw them run figures.py with Python 3.14, Matplotlib 3.11.2 and NumPy 2.5.5. To rebuild the paper run formats.py and then tectonic Preprint.tex (Tectonic 0.17.0). Substitute another wrapper name for other layouts. Edit body.tex and refs.tex for shared content, formats.py for titles and abstracts.
