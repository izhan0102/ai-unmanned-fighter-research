# Portable replay of the external recording result

4 December 2026. I released a small standard-library package that verifies the external result from derived features, saved parameters and held-out scores. It runs outside the research checkout without NumPy, pyulog, raw ULogs, a GPU or network access. No model was fitted and the completed nine-fit branch remains closed.

## Released artifacts

The [ZIP](../08_reproducibility/external_recording_replay_v0_1.zip) is 94,027 bytes. Its SHA256 is `d8da2ce6cd6daf5973596eeb588e22304cbee69ffd7ab0cf1b730f94869b96db`. The [package instructions](../08_reproducibility/external_recording_replay_v0_1/README.md) describe execution and scope. The package contains 24 manifest-bound files plus its manifest, including 22 byte-for-byte copies of source artifacts. Source paths, attribution and hashes are retained in provenance.json.

Extract it into a new folder. From that folder, run with Python 3.10 or later:

```console
python -I -S replay.py --output ../external_replay_report.json
```

On this Windows machine I tested Python 3.13 with `-I -S`. Omitting the output argument prints the report; an existing output path is never overwritten. A successful replay exits zero and reports `passed: true`.

## What is recalculated

The replay verifies the supplied admission ledger and 107 derived feature records, comprising 64 labelled evaluation recordings and 43 unknown-only training candidates. It checks the unchanged three-fold membership, date/identity separation, training-only summary statistics, assigned labels, weights and U/W class mass.

All nine saved parameter sets reproduce the held-out predictions. Their weighted objectives and normal-equation gradients agree with scalar standard-library arithmetic. Four hand-derived metric fixtures pass. Exact Fraction tie-block AP and pairwise AUC reproduce all nine fold metric sets, all macro contrasts, pooled secondary metrics and every one of the 49 declared deletion views. There are 46 nonempty views and three empty selected deletions; the latter repeat the baseline.

The primary AP(U)-AP(W) difference remains **-0.05147223147223143**, or **-5.147223147223143 percentage points**. The tiny final-digit difference from the original NumPy mean is arithmetic rounding, not a new result. Saved-parameter prediction differences are at most approximately 1.11e-16 and objective gradients at most approximately 1.74e-16. No score rounding, new hyperparameter, feature search or model refit was introduced.

## Isolated validation

The [validator](../00_admin/check_external_portable_replay_v0_1.py) extracts a CRC-checked ZIP into a fresh system-temporary folder outside the checkout after checking extraction paths, total size and absence of symlink entries. It runs with `-I -S`, supplies an unusable PYTHONPATH and inspects imports against the interpreter's standard-library module inventory. The only imported roots are argparse, fractions, hashlib, json, math, pathlib, statistics and sys.

| Test in a separate copy | Outcome |
| --- | --- |
| Unmodified package, isolated interpreter | All checks pass and the primary result reproduces. |
| One held-out score increased by 0.1, original manifest retained | Rejected for an integrity mismatch. |
| One feature increased by 1.0, only its manifest entry updated | Rejected by the training-only preprocessing check. |
| Existing output file supplied | Rejected; the original file hash is unchanged. |

The [complete validation record](../04_data/external_portable_replay_v0_1/validation.json) preserves interpreter output, exact modifications, temporary paths and failure reasons. Modified copies remain outside the published package. The ZIP and published package are unchanged after testing. The [summary checks](../07_logs/part_90_portable_replay_checks.json) are also retained.

## Interpretation and remaining work

This improves reproducibility of a negative empirical result. It verifies a derived-artifact chain, not raw sensor feature extraction or the original fitting process. The earlier raw-dependent checker covers a separate scope with the same source parser. Neither check confirms physical labels, independent physical flights, causal explanations or a deployment benefit.

The manifest is an integrity reference, not a signature. The specified changed-feature test exercises numerical checks beyond hashes, but it does not establish resistance to every coordinated modification. Separate arithmetic implementations in one workspace are not independent personnel replication.

The literature addendum and its unresolved priority leads are unchanged. Novelty remains unestablished, and the study still concerns offline public unarmed UAV fault-monitoring evaluation. A portable result does not resolve physical timing or demonstrate an aircraft capability. It supplies a compact artifact for a future bounded empirical report while preserving those limitations.
