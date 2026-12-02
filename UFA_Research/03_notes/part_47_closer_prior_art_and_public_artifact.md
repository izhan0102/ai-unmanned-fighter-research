# Part 47 — Closer prior work changes the contribution decision

Date: 2 December 2026. Targeted primary reading, not exhaustive review or reproduced scores.

## Additional primary work

**P41 — Anıl Sezgin, Federated Flight Anomaly Detection with Self-Supervised Forecasting: A Flight-Disjoint Evaluation**, Sensors 2026, DOI [10.3390/s26206376](https://doi.org/10.3390/s26206376). I reviewed Section 3.1, the session-disjoint protocol description and Data Availability. The paper explicitly distinguishes date-hour session proxies from physical vehicles and includes an additional session-held-out evaluation. Its availability statement links a public Zenodo code artifact. Generic session-aware evaluation and the distinction between sessions and vehicles therefore cannot be my claimed contribution. I did not review all model mathematics, execute training or verify its scores. The attempted PMC route returned a browser check; the public publisher HTML was accessible and archived.

**P42 — Yinpan He, Zhen Lu, Yi Deng and Di Wang, FG-DeformT: Grouped Deformable Temporal Modeling for Flight-Level Aircraft Anomaly Detection**, Sensors 2026, DOI [10.3390/s26103189](https://doi.org/10.3390/s26103189). Sections 5.3–5.4 already describe grouping before windowing, training-only normalisation and a random-window reference comparison. Data Availability says generated code and processed data are available on reasonable request. I have not acquired those requested artifacts or contacted the authors. This further rules out claiming ordinary grouped evaluation as new; exact implemented source identities and partitions remain uninspected for this paper.

**S34 — SplitTrace**, an experimental [creator-owned sensor/EEG provenance tool](https://github.com/R-Koda/splittrace), README pinned to revision `9fc677d224812007338a02e9e086b061e16cb9f5`. It already distinguishes declared sample ancestry, recording identity, intervals and unknown metadata. Its documentation cautions that a shared recording alone need not violate every evaluation policy. This is relevant software prior art, not a peer-reviewed aircraft result or independently validated benchmark. I read the README's contract/policy/limitations sections; I did not install or run it.

## The public artifact is a real advance in access

Following P41's own link, I acquired the complete 15,802-byte [Zenodo code archive](https://doi.org/10.5281/zenodo.22995000), verified its registry MD5 and recorded SHA-256 and member CRCs. This differs from the earlier bounded unsuccessful searches for P39/P40: it concerns a newly reviewed paper with an explicit artifact link. It does not establish that P39/P40 artifacts are unavailable.

Static review of source-identity and annotation handling is documented in Part 48. No author module was imported or executed; no training command was run. Published performance is not reproduced simply by acquiring code. The archive does not include saved fitted models, predictions or the generated per-sequence manifest, so exact metric reproduction remains a separate task.

## Decision

I reject these as standalone novelty claims: grouping by recording/session, ordinary provenance checking, or a generic random-window-versus-grouped comparison. The existing case studies remain useful supporting evidence. A specific artifact behaviour can motivate a narrower question, but its presence is not proof that published scores are wrong or that a new correction improves them.

The next review should test a precise, bounded question using inspectable evidence and distinguish reproduced artifact behaviour from unmeasured scientific impact. I will not compensate for missing novelty by adding an LLM or more model sweeps.

Archived source hashes and access outcomes: `07_logs/part_47_source_acquisition.json`. Pinned tool review: `07_logs/part_47_splittrace_documentation.json`. Original code-record metadata, ZIP, member list and checksum evidence: `01_sources/artifact_metadata/S35_P41_code_record.json`, `S35_federated_code.zip`, and `07_logs/part_47_published_code_acquisition.json`.
