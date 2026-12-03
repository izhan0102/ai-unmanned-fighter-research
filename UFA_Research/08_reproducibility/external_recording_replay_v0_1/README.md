# External UAV recording result replay

This package recalculates the completed recording-level result using Python 3.10 or later and only the standard library. It includes derived features, saved model parameters, labels, weights, memberships and scores. It needs no NumPy, raw telemetry, parser installation, network service or GPU. It does not fit or retrain a model.

## Run

Extract the ZIP into a fresh folder. From that folder run:

```console
python -I -S replay.py --output ../external_replay_report.json
```

On Windows, use `py -3.13 -I -S replay.py --output ../external_replay_report.json`. Omit `--output` to print the report only. An existing output file is never overwritten. Success exits zero and reports `passed: true`; failed integrity or arithmetic checks exit nonzero.

## Checks

The replay checks its manifest, four hand-derived tied-score metric fixtures, recorded admission decisions, 107 eight-column derived feature records, all nine saved parameter sets, held-out identities and calendar dates, training-only preprocessing, assigned labels, class weights, U/W class mass, weighted objectives and normal-equation gradients. It reconstructs saved predictions and independently recalculates nine fold metric sets, all macro contrasts, pooled secondary metrics and 49 declared deletion views. Three selected groups have no admitted labelled data and their deletions repeat the baseline. No view is an independent replication or confidence interval.

Q trains only on labelled records. U adds eligible unannotated training recordings as assumed Normal. W uses labelled training but matches U's negative class mass. Only the 64 labelled recordings provide evaluation truth. The result is a negative equal-fold AP(U)-AP(W) difference for this fixed cohort; its interpretation remains bounded by the protocol.

## Limits

Features are supplied, not re-extracted from raw ULogs. The package cannot independently confirm physical labels, sample-level sensor values, genuine flight independence, causal mechanisms, population uncertainty or the original fitting procedure. The copied raw-dependent check report documents a different earlier verification scope and is not rerun here. Original synthetic solver fixtures are included as historical records only. Arithmetic replay does not establish novelty or an integrated aircraft capability.

The manifest detects modification relative to the supplied reference; it is not a signature or proof of origin. Someone replacing both data and manifest can alter that reference. The separately tested numerical checks catch the specific modified-feature case documented in the research archive, not every coordinated modification.

## Sources and attribution

Source data are UAV-SEAD by Aykut Kabaoglu and Sanem Sariel: https://arxiv.org/abs/2602.13900v1 and https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset . Source revision and CC BY 4.0 declaration are recorded in provenance.json. The source licence is https://creativecommons.org/licenses/by/4.0/ . The source creators retain attribution. Derived features and scores reflect the project's transformations and statistical baselines, not a reproduction of a published neural detector. Original annotations do not certify exact physical fault boundaries. No original PDF or raw ULog is redistributed here. No new blanket licence for unrelated code or source materials is asserted.

provenance.json lists every byte-identical copied artifact and source hash. Automated assistance and the absence of independent personnel replication are recorded. The full repository retains raw-dependent verification and the source-reading history.
