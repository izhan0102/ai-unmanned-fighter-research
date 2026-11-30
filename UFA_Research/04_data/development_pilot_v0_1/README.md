# Development pilot v0.1

I constructed 36 examples in 12 source-case clusters to check the task definition and evaluation plumbing. These are fictional, deliberately simple fixtures, not real mission data, a representative language sample, expert-validated labels, or themselves performance results. I subsequently ran a parser and one local model; measured outputs are recorded separately in `06_experiments/results` and discussed in the Part 6 note.

- `inputs.jsonl`: instruction text and logging identifiers only.
- `references.jsonl`: provisional reference interpretations, family/relation labels and rationale; never supplied to the model.
- `label_audit.csv`: one entry per source case; independent annotation is explicitly not done.
- `contrastive_pairs.json`: two pairs in which a meaning change requires an output change.
- `task_contract.md`: visible task definition for every comparison condition.

I keep three wording variants per source case. Within a source case, the reference interpretation stays the same. Across D002/D011, AGL versus MSL changes the reference field. Across D001/D012, feet versus metres changes the canonical numerical value. These are negative controls against declaring every similar-looking input equivalent.

I deliberately make missing information and contradictions conspicuous at this stage. Strong performance here would not establish robustness to subtle natural language, genuine operator requests, unfamiliar aircraft or operational conditions. The examples test metadata interpretation, not flight physics. This scaffold does not by itself justify an aviation-specific research contribution.

I can rebuild the data with `python UFA_Research/00_admin/build_development_pilot.py` and run mechanical checks with `python UFA_Research/00_admin/validate_development_pilot.py` from the repository root. The checks cover file integrity, schema invariants, reference grouping and exact conversion examples; they cannot independently prove that the natural-language labels are correct.

Before making benchmark claims, I need an independent label/meaning review, a wider and appropriately sampled task distribution, a competent baseline, a held-out dataset, and measured model outputs. I will revise or discard these fixtures if the task proves unhelpful.
