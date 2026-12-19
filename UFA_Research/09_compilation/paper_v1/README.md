# When Session Weights Reverse a UAV Fault Detection Comparison

Muhammad Izhan · Independent researcher · Bengaluru, India · 19 December 2026

[Read the paper](Preprint.pdf) | [Download PDFs, editable sources and calculation files](Publication-kit.zip) | [Inspect the numerical results](sensitivity.json)

## What the paper adds

I tested how much two analysts can disagree if they use exactly the same scores and onset assumptions but give different weights to sessions. Keeping all 12 ALFA sessions, moving five percentage points between 2018-07-30-16 and 2018-09-11-15 can make both AP and AUC favour either policy, depending on the direction. The transfer removes 60% of the donor's original weight. The more ordinary row-count weighting preserves the initial disagreement. The UAV-SEAD recording study asks a different question and its effects stay separate.

This is a post hoc empirical result. Neither a new optimisation method nor priority in the literature has been established. The data do not evaluate a fighter aircraft, autonomy, an alarm system or flight safety.

## Editions

| Entry point | Intended use |
|---|---|
| [Preprint](Preprint.pdf) | Named single-column manuscript for author review |
| [Anonymous](Anonymous.pdf) | Removes the author and project link. A public copy can still identify the author through a title search. |
| [IEEE](IEEE.pdf) | IEEEtran conference layout |
| [ACM](ACM.pdf) | acmart manuscript in nonacm mode, with no assigned event or publication rights |
| [Springer](Springer.pdf) | LNCS proceedings layout |
| [Elsevier](Elsevier.pdf) | elsarticle preprint layout |

Each edition uses its matching .tex file plus body.tex, refs.tex and transfer.pdf. The kit includes a separate source folder for each edition. Compile its main.tex with Tectonic. In this repository use, for example, `tectonic Preprint.tex`. Edit body.tex and refs.tex once. Edit formats.py and rerun it to change the shared title, authors or abstract. It overwrites six entry points. Class versions and engines can change pagination. These are working layouts, not publisher approvals.

## Reproduce the weight calculation

From this directory run `python sensitivity.py` with Python 3.10+ for the exact rational calculation. Run `python verify_lp.py` with NumPy and SciPy for a separate numerical check. Run `python plot.py` with Matplotlib and NumPy to regenerate the figure. In the kit use the same scripts under analysis/09_compilation/paper_v1, keeping the sibling data tree. Work in an extracted copy because the scripts regenerate outputs. Figure export may depend on installed fonts.

The endpoint inputs under 06_experiments/results are the paired AP details and paired AUC session records. The exact computation uses their stored fractions, checks feasibility and scans directed session pairs. The numerical check uses separately exported floating-point CSVs and solves four linear programs with the HiGHS solver. Variables are the 12 weights and 12 absolute-deviation bounds. Each problem minimises half the sum of bounds with nonnegative weights, sum one and one weighted endpoint equal to zero. The scripts also check both metrics under each five-point transfer. These checks share the original endpoints. No refitting or independent human replication is implied.

For the underlying work see the [evidence table](../v0_1/results_for_compilation.csv), [literature supplement](../v0_2/literature_addendum.md), [score and recording replay index](../reproducibility_index_v0_1.json) and [new analysis record](../../03_notes/part_91_weight_sensitivity_and_manuscript.md). Raw recordings and third-party papers are excluded.

## Before submitting

Read and approve the manuscript and every declaration yourself. Verify that the independent affiliation is appropriate. Supply a correspondence address in the chosen venue's system and confirm funding, competing interests, contributor roles and data permissions. The manuscript describes substantial assistance with the research and drafting. Check the venue's current authorship and disclosure rules. Review the target's length, bibliography, preprint, anonymisation and supplementary-material rules. The entire kit identifies the author. Never upload it as an anonymous supplement. Choose a single appropriate peer-review venue at a time. No submission, publisher endorsement or acceptance is represented here.
