# Failure audit and metadata validator

Date: 30 November 2026.

I added a non-executing metadata validator that flags contract failure, parser disagreement or unsupported parser coverage. It never repairs outputs or loads reference files. I replayed all 36 saved JSON-only predictions, then loaded provisional references for the audit. Historical model results and reference labels remain unchanged.

The replay yields 13 parser agreements, 15 structured disagreements and 8 contract failures. I inspected saved examples of invented units/references/sites, conflicting durations, invalid status and incorrect feet-to-metre conversion. I documented exact arithmetic and the limitation that the development-fitted parser is not an independent oracle.

Seven validator tests passed. I generated a separate replay graph from saved counts and visually reviewed it. Source hashes, full per-case JSON and a compact CSV audit are retained. No inference rerun, physical test, independent annotation or held-out evaluation was performed.

Following the suggestion to consider a larger model, I screened the upstream Qwen3-4B-Instruct-2507 card and bartowski Q4_K_M artifact metadata. I saved a pinned candidate revision, published digest, file size and momentary RAM/disk snapshot. The candidate is not downloaded or evaluated; current memory headroom is limited. The feasibility note distinguishes upstream weights from a third-party quantisation and a configuration comparison from a controlled parameter-count experiment.
