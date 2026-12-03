# Frozen external experiment artifacts

Executed 4 December 2026, offline public unarmed UAV fault monitoring. The original result file retains its execution-time pending-check status; see `verified_completion.json` and the separate check report for the subsequent completed verification. No model was refitted for checking.

- `config_before_features.json`: frozen inputs, code/parser hashes, software and eight predictor names.
- `fixtures_before_real_fits.json`: four hand-derived ranking fixtures and two separate synthetic weighted-ridge fits, before real fitting.
- `admission_before_fits.json`: post-content fold membership and gates, written before all nine real fits.
- `model_fold_<fold>_<arm>.json`: complete preprocessing, coefficients, objectives, training identities, assumed labels and weights for each of the nine fits.
- `predictions.json`: held-out scores, source labels, identities and groups for all three arms.
- `fold_metrics.json`: per-fold AP, AUC and prevalence references.
- `group_deletion_views.json`: all 49 prespecified dependent deletion views, without refitting.
- `result.json`: original execution result, primary mean and secondary descriptive summaries.

The selected-cohort manifest is under `04_data/external_recording_design_v1_0`; acquisition, full admission reasons and eight-column derived features are under `04_data/external_recording_execution_v1_0`. Raw logs stay outside Git in `.local_runtime/external_recording_experiment_v1_0`, named by SHA256.

On the original Windows environment, verify without fitting:

```powershell
py -3.13 -X utf8 UFA_Research/00_admin/check_external_recording_experiment_v1_0.py
```

This checker needs the ignored raw logs plus isolated pyulog 1.4.0 and NumPy 2.2.6 installations recorded by task 7. The acquisition script with `-Resume` rechecks complete local contents or downloads the identical frozen objects; it does not redraw the cohort. A fresh experiment execution uses the runner script only when its results directory does not already exist. Do not remove the preserved results to obtain another run. Use a separate checkout for replication, retaining the frozen design and reporting any environment changes.

The plots can be regenerated from saved results alone using the plotting script and the local Matplotlib environment. The independent arithmetic checks are not independent researcher replication or confirmation of physical fault labels. The study provides no aircraft-control or operational performance claim.
