# Part 68: a runnable evidence artifact without the local feature cache

2 December 2026. I built a self-contained saved-score replay package. It is a tangible reproducibility deliverable, not a new learning method or a fresh training reproduction.

The [standalone ZIP](../08_reproducibility/uav_policy_score_replay_v0_1.zip) is 1,545,781 bytes and contains seven original score/reference/metadata inputs, a standard-library replay script, source provenance, instructions and an integrity manifest. Copied inputs retain their original SHA-256 hashes. Raw telemetry, feature values, fitted model files, model weights and external services are not needed to run it.

With Python 3.10 or newer, extract the ZIP to a new directory and run:

```console
python -I -S replay.py --output report.json
```

On this Windows machine I used `py -3.13 -I -S replay.py --output report.json`. The output filename must be new. Omitting the output argument prints the report without writing a file. A successful run returns exit code zero with `passed: true`.

I tested extraction into a new temporary directory outside the repository. `-I -S` isolates the interpreter and disables third-party site-package loading. The script imports only standard-library modules and makes no network calls; I did not enforce an operating-system network sandbox. It recalculated all 36 session metric rows, three pooled metric sets, paired summaries and influence ranges from the 46,967 saved prediction rows. It also checked 1,692 membership records and the included class-mass bookkeeping. Six hand-derived metric fixtures cover ties and single-class cases.

In a separate scratch extraction I added one newline to a reference file. The verifier correctly rejected it as a checksum mismatch and exited nonzero. The original package SHA-256 remained `ec90a660dcd51a40fb26355020324a4c9ba4387a9ed9e6e8e2c7498bd6cd5767`. A supplied checksum manifest is an integrity reference, not a security signature against someone who can replace both manifest and data.

The [isolated test record](../07_logs/part_69_isolated_package_checks.json) and [replayed result](../06_experiments/results/portable_score_replay_v0_1/result.json) preserve the actual outcomes. This verifies saved-score arithmetic and included metadata consistency. It cannot verify model fitting without the raw feature cache, physical label correctness, independent flights, external generalisation or novelty. The larger repository's separate feature-dependent checker remains the training/prediction reconstruction record.
