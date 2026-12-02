# Population follow-up after the two-input replay

Date: 2 December 2026. This follow-up is defined after observing 2,054 zero-labelled rows for the explicit unknown and 264 for the normal-named control. It is not independent confirmation of those known outcomes. The published 49,165-row corpus summary is also already known; do not tune inputs or code to match it.

## Source and scope

Acquire the complete registry-listed `processed.zip` (271,996,798 bytes) into ignored local storage, with a 300,000,000-byte hard response cap. Verify exact size, registry MD5 and a new SHA-256 before use. Full download avoids thousands of separate range requests for 1,590 CSVs. Extract only the exact CSV allowlist from the frozen directory inventory: declared uncompressed total 346,327,239 bytes, below a 400,000,000-byte cap. Verify each path stays within the new intended local directory; reject traversal, backslashes, absolute paths and symlinks. Check each complete member size/CRC/SHA. Do not extract bag/MAT files or overwrite prior cases.

Run the same three reviewed preprocessing functions with the same pinned NumPy/pandas versions, at 10 Hz, on every one of the 47 exact folders. Preserve failures/None outputs and denominators. Save source manifests, per-sequence grid/label rows, shapes, label histograms and aggregates, not physical feature values. No model training or aircraft interface is permitted by this experiment.

## Population comparison

Report usable sequence count, rows, artifact-assigned zero/nonzero label counts and grid mass under (a) unchanged artifact output and (b) an explicit policy excluding only the `no_ground_truth` sequence from labelled evaluation. All other returned labels remain unchanged. Report source-name candidate and date-hour counts with their unverified-physical-independence caveat. The effect concerns local preprocessing eligibility and assigned-label population; no healthy-state truth or published AUC/F1/false-alarm effect follows.

## Metadata-only partition follow-up

Review and execute only the artifact's pure `assign_folds` function in addition to the three earlier functions. Construct the same sorted per-sequence identity/date-hour/onset metadata from the locally replayed preprocessing outputs. Replay the artifact's flight-mode fold assignment for three folds and the five default seeds 0,1,2,3,4, once with all usable inputs and once after explicit-unknown exclusion. Do not run neural/model code or the session-mode splitter.

Compare **pairwise coassignment** among common retained sequences, invariant to a permutation of fold labels, as the primary partition endpoint. Also record raw fold-ID differences and the best fold-label permutation. A global renumbering is not a substantive partition change. This is a local data-preparation/split-function replay, not proof of the authors' exact historical folds, fit results or performance. Preserve zero changes as a negative finding.

## Checks

Independently derive all time grids and assigned-label boundaries from canonical integer CSV times using the standard library. Verify population totals, exact quarantine differences, agreement with the first two replay cases, source checksums and fold-coassignment counts. Retain the first outcome and any mismatch. Source integrity, data validity, label policy, partition topology and detector performance remain separate claims. Novelty is not established by this follow-up.
