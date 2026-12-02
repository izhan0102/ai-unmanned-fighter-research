# Self-contained score replay and numerical sensitivity protocol

2 December 2026. Earlier scores and study results are inspected. This is an artifact/reanalysis task, not a new model study, external confirmation or novelty claim. Precision-specific results below have not been computed when this record is written.

Build a Python standard-library-only package containing the saved three-arm predictions, reference metrics, membership/fit logs and source feature-export metadata. Preserve original bytes and provenance hashes. The package must run outside this checkout with site packages disabled and no local feature cache, network access or imports from the research repository. This verifies saved-score analysis and bookkeeping, not re-execution of model training or verification of physical labels.

Before data replay, check six hand-derived ranking cases, including ties, perfect/reversed ranking and single-class samples. Recalculate all 36 session metric rows, three pooled metric sets, macro means, paired effects and leave-one-group influence. Check score identities, membership counts, holdout separation and recorded class-mass matching where supported by the included metadata.

Perform exploratory saved-score sensitivity at full precision and rounding to 12, 10, 8, 6 and 4 decimal places using Python round. Keep all levels regardless of direction. Recompute session AP(U)-AP(W), mean/median, positive/negative/tied counts and deletion range. Report numerical changes without replacing original scores. Survival under these levels is not invariance under every numerical perturbation or new physical evidence.

Verify package checksums on every run. In an isolated scratch extraction, introduce one byte change in a reference file and require the verifier to reject it; preserve the original package. This is integrity detection relative to the supplied manifest, not a security signature or authentication against an adversary who can replace the manifest.

Save an exportable standalone ZIP, independent-run report, failed-tamper evidence, precision results and concise use instructions. No new model fits, weight downloads, new source acquisition or fighter/flight-control implementation. Do not reopen the closed model-sweep branch or call packaging a new research algorithm.
