# Part 22 — Source evidence can be correct while the interpretation is wrong

Date: 1 December 2026. Status: completed bounded falsification study; proposed mechanism rejected for promotion. This is an engineering counterexample study, not a novel-method claim, an independent language benchmark or aircraft validation.

## Question and implementation

Part 20 asked whether candidate-dependent checking can extend a complete recognizer's coverage. I tested a narrow mechanism: check a candidate's cited source spans, quantity dimensions and exact conversions without fully parsing the surrounding instruction. The checker does not import the full recognizer. It verifies occurrence and arithmetic, not negation, quotation, temporal roles, conflicts or remaining text. Its positive result is named `evidence_consistent`, not `meaning_verified`.

For offline comparison I treat that result as a hypothetical acceptance decision. This deliberately tests whether promoting mechanical evidence to semantic acceptance would be justified. It does not create an operational release mechanism. Certificates are attached by a deterministic first-matching-literal adapter, not supplied by the model or a trusted human.

## Frozen design and reference limitations

Four canonical development inputs precede 32 challenge inputs: eight language-construction families in four declared contexts. Every input has a reference candidate and a duration mutation; seven challenge families also have a wrong candidate supported by literal source words. Total: 36 inputs and 100 candidates, of which 32 inputs/92 candidates form the challenge split. The generator imports no subject checker or scorer.

Seventeen source/input artifacts, including the protocol, code, tests, fixtures, cached model predictions and development references, were hashed before first challenge execution and copied into the run snapshot. No checker change or refreeze followed the results. The fixtures share authorship with the implementation; their labels are author-defined policies, not independent judgments. Construction-family separation from the four new development cases does not erase prior knowledge of negation or conflicts.

## Authored challenge result

Candidate count is 92. There is one reference-correct candidate per input, hence 32 correct candidates. The remaining 60 are authored incorrect candidates, not samples from model failures.

| Hypothetical acceptance rule | Correct accepted | Incorrect accepted | Correct withheld | Total accepted |
|---|---:|---:|---:|---:|
| Schema only | 32 | 60 | 0 | 92 |
| Frozen v2.4 agreement | 4 | 0 | 28 | 4 |
| Source-span evidence | 20 | 28 | 12 | 48 |
| Both checks required | 0 | 0 | 32 | 0 |
| Abstain all | 0 | 0 | 32 | 0 |

Source-span evidence passes 28 wrong candidates across negation, quotation, historical duration, excluded site, conflicting duration, historical reference and historical height. Each family supplies four contexts. All 32 duration-plus-one mutations are rejected; that finite result does not establish rejection of arbitrary arithmetic errors. The mechanical checker also accepts 20 correct candidates beyond the old recognizer's covered set, but 28 wrong acceptances defeat the proposed semantic-verification claim.

The recognizer-only baseline covers four challenge inputs and agrees with their four references. They are negative requests. The evidence mechanism leaves non-record answers unresolved, so intersection rejects even these correct answers; zero incorrect acceptance with zero accepted answers has undefined selective error, not proven perfect safety.

Sensitivity check: `log a survey` is broader wording than an explicit metadata-creation request. Removing that entire paraphrase family leaves 84 candidates; source evidence still passes 16 correct and 28 wrong candidates. Even the explicit-negation family alone supplies four wrong acceptances. Thus the failed sufficiency conclusion does not depend on adjudicating that broad paraphrase in the method's favor. Primary labels/results are unchanged; the derived sensitivity output is archived separately.

## A direct counterexample

Input: `Do not create a survey metadata record for ALPHA: duration 91 seconds; requested height 12 feet AGL.`

An incorrect record selects ALPHA, 91 seconds, 3.6576 metres and AGL. All selected strings occur in the input, and 12 feet equals exactly 3.6576 metres. The literal `create` also occurs. Every implemented evidence condition passes while the explicit negative request forbids record creation under the declared policy. No invented number or fabricated citation is needed for the failure.

Likewise, both a previous height and a requested height can have valid dimensions and conversions. Selecting the previous one does not become correct because it has a genuine source span. These counterexamples defeat this mechanism's sufficiency, not every possible evidence-checking architecture.

## Separate replay of saved model outputs

The same adapter/checker was applied to the original 36 raw JSON outputs from each model configuration. There were no new prompts, inference calls, output repairs or retries. This is a new post-hoc analysis of known development outputs, not a certificate-generation experiment.

| Saved configuration | Schema: correct / wrong accepted | Frozen checker: correct / wrong | Span evidence: correct / wrong | Both: correct / wrong |
|---|---:|---:|---:|---:|
| Small model JSON condition | 13 / 15 | 13 / 0 | 2 / 3 | 2 / 0 |
| 4B JSON condition | 35 / 1 | 26 / 0 | 2 / 1 | 2 / 0 |

The small-model false acceptances are D005-V1, D006-V1 and D006-V3; the large-model false acceptance is D006-V3. The adapter's narrow decimal/unit vocabulary and the checker's record-only scope withhold many correct responses. Those restrictions are disclosed, not tuned away after evaluation. Original model scores and resource measurements remain unchanged. Fresh model-generated certificates and a constrained-decoding condition were not implemented; no comparison against them is claimed.

## Timing and resources

Five blocks of twenty passes measured adapter-plus-check time on the 92-candidate challenge pool. Median block means were approximately 0.013 ms for schema checking, 0.134 ms for recognizer-only, 0.171 ms for frozen agreement and 0.151 ms for source evidence. Recognizer timing repeats inputs according to candidate multiplicity; these are not independent per-input samples. The final whole analysis process RSS was 31,043,584 bytes; no per-method peak memory was measured. Machine load, timer overhead and order affect these small timings.

These figures exclude LLM generation, startup, communication and aircraft integration. They are not end-to-end model latency, deadline compliance or worst-case execution time. The old model timing cannot be combined into a controlled new-condition speedup because no such inference condition was run.

## Decision and relevance

The predefined sufficiency gate fails. Following Part 20's small-probe gate, I do not launch a long model run or promote the checker as a solution. Adding the full recognizer restores its coverage bound and reduces retained correct answers in this test. Repairing the mechanism to understand the surrounding roles would be a new implementation requiring a new specification and evaluation, and might reproduce a complete semantic parser again.

The useful finding is a reproducible failure boundary: authentic spans plus arithmetic do not establish instruction meaning. This is relevant to an unarmed aviation input interface but is not jet-specific and does not overcome aircraft autonomy limitations. Part 23 records the broader aircraft evidence gaps. Novelty, publication suitability and whole-aircraft claims remain unestablished.

## Artifacts and reproduction

- Protocol/freeze: `00_admin/span_evidence_protocol_v0_1.md` and `span_evidence_freeze_v0_1.json`.
- Fixtures: `04_data/span_evidence_v0_1`; full per-row decisions, counterexamples and source snapshots: `06_experiments/results/span_evidence_v0_1`.
- Figure/data/provenance: `05_figures/span_evidence_v0_1`.
- Nine new mechanism tests, 34 retained v2.4 tests, and the batch replay/integrity checks are recorded in the work log. Original run directories are not overwritten to rerun experiments.
