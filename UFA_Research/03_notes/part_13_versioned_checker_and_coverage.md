# Versioned recognition fixes and the coverage limitation

Date: 30 November 2026.

I implemented a separately versioned full-consumption recognizer for an explicitly bounded subset of the fictional metadata task. It reads complete number expressions, preserves source character spans, uses exact rational unit conversions and separates syntax consumption from supported semantic policy. Unknown text is not deleted or silently ignored. Candidate responses are never repaired or executed.

I saved the specification before implementation/replay. v2.0 and its 101-row development replay remain retained. Code review then identified a double-negation combination; a v2.1 specification and separate implementation abstain on that combination. The separate v2.1 replay has identical counts on the existing 101 candidates. Ten original v2.0 software checks passed; the expanded v2.1 suite has eleven checks, including the repeated ten and a double-negation regression check. These are not 21 independent new behaviours or held-out tests.

## Measured replay results

| Pool / checker | Released candidates | Wrong released | Correct withheld / correct available |
|---|---:|---:|---:|
| Authored probe candidates (N=23), Original checker | 12/23 | 8 | 9/13 |
| Authored probe candidates (N=23), V2.1 checker | 12/23 | 0 | 1/13 |
| Saved 0.6B responses (N=36), Original checker | 13/36 | 0 | 0/13 |
| Saved 0.6B responses (N=36), V2.1 checker | 9/36 | 0 | 4/13 |
| Saved 4B responses (N=36), Original checker | 35/36 | 0 | 0/35 |
| Saved 4B responses (N=36), V2.1 checker | 11/36 | 0 | 24/35 |

On targeted probes, both checkers release 12/23 candidates, but the original releases eight provisionally incorrect responses while v2.1 releases none. This is equal observed release coverage on deliberately authored development candidates, not threshold matching on an independent distribution. The checker was developed with knowledge of the probes, so this result is evidence of repaired development behaviour, not a generalisation claim.

The six unlabelled boundary cases are kept outside reference-error totals. v2.1 abstains on all six; the original agrees on four. No universal correctness label is inferred for those inputs.

## The regression that prevents an overall-success claim

The recognizer covers 13/14 provisionally labelled probe instructions, but only 11/36 original instructions. Its own interpretations agree with provisional references on those covered inputs. That narrower grammar loses correct model outputs: four of the smaller model’s 13 correct responses and 24 of the larger model’s 35 correct responses are withheld. This is a major usability limitation, not a minor caveat.

On the common v2-covered subset of original instructions, old and new checkers have the same release/error counts. The apparent protection on excluded forms comes from abstention, not demonstrated understanding. The remaining 4B error D006-V3 is outside v2 coverage; I do not describe withholding it as correctly interpreting its contradiction.

P013 supplies an equivalent-duration explanation (`which are the same value`) outside the declared grammar. Its correct candidate is withheld rather than having the explanation discarded. More complex paraphrases, preposed fields and additional explanatory clauses account for much of the original-data coverage loss. I retained per-case reasons instead of adding case-ID exceptions to recover a headline score.

## What is improved and what is not

The known typographic/synonymous/separated negation cases, compound-number cases, explicit site exclusions and declared reference selection receive the intended provisional interpretations inside the new grammar. Source spans preserve raw offsets through the one-character apostrophe normalisation. A numeric suffix cannot be accepted if the whole quantity expression or remaining instruction is unrecognised.

These are engineering fixes informed by the failures, not established novel techniques. A full recognizer can still implement the wrong semantics, and span coverage is not a semantic proof. Recognizer-only output is sufficient on its covered subset, so these data do not establish that the LLM adds value there. No additional model inference, new latency measurement, independent annotation, statistical significance claim or aircraft result is produced.

Selective error is reported only over released labelled candidates and is undefined when there are none. The abstain-all baseline withholds all correct candidates; it is not assigned zero selective error. Schema-only checking releases every contract-valid candidate regardless of meaning. Raw counts and all four baselines are retained separately for authored probes and the two saved model-output pools.

## Next decision

I need to address useful coverage without returning to substring extraction or memorising test sentences. The next specification should identify compositional language constructions to support and measure their effect separately. Broader claims require further methods/artifact comparison and an evaluation procedure that does not relabel these development cases as unseen. The present evidence does not yet justify a novel-method paper or an overall solution claim.

Evidence: `00_admin/metadata_recognizer_v2_spec.md` and its v2.1 correction; both `metadata_v2*_development_v0_1` result directories; full traces, snapshots and the compact v2.1 CSV; figure under `05_figures/metadata_v2_development_v0_1`. `report_metadata_v2.py` verifies source hashes and regenerates this report and plot from saved results.
