"""Register targeted primary reading and retain the scope/contribution decision."""
from pathlib import Path
import csv,hashlib,json
ROOT=Path(__file__).resolve().parents[1]


def main():
    sources=[
        ['P34','On Optimal Data Splitting for Split Conformal Prediction','version-pinned primary preprint','https://arxiv.org/abs/2606.31600v1','2026-12-01','Part 34: 26-page PDF archived; targeted text pages 1,2,10,11; visual 10; theory/proofs and numerical results not reproduced'],
        ['P35','Calibrated but not safe: Conformal prediction intervals for turbofan remaining useful life near end of life and under operating shift','publisher-hosted primary article','https://doi.org/10.55529/jaimlnn.62.106.119','2026-12-01','Part 34: 14-page PDF archived; targeted text pages 1,3,4,5,11; visual 4,5; source-reported methods only, code/results and journal quality not independently assessed']]
    p=ROOT/'04_data/source_register.csv'
    with p.open(newline='',encoding='utf-8') as f:existing=list(csv.DictReader(f))
    assert not any(r['id'] in {'P34','P35'} for r in existing),'Refusing duplicate registration'
    with p.open('a',newline='',encoding='utf-8') as f:csv.writer(f).writerows(sources)
    (ROOT/'01_sources/bibliography/P34.bib').write_text('''@misc{das2026splitting,
 title={On Optimal Data Splitting for Split Conformal Prediction},
 author={Sayan Das and Bahram Yaghooti and Todd A. Kuffner and Soumendra N. Lahiri},
 year={2026}, eprint={2606.31600}, archivePrefix={arXiv},
 url={https://arxiv.org/abs/2606.31600v1}, note={Version 1, 30 June 2026; manual transcription}
}
''',encoding='utf-8')
    (ROOT/'01_sources/bibliography/P35.bib').write_text('''@article{domingues2026calibrated,
 title={Calibrated but not safe: Conformal prediction intervals for turbofan remaining useful life near end of life and under operating shift},
 author={Nuno Alexandre Soares Domingues and Danish Ather}, year={2026},
 journal={Journal of Artificial Intelligence, Machine Learning and Neural Network},
 volume={6}, number={2}, pages={106--119}, doi={10.55529/jaimlnn.62.106.119},
 url={https://doi.org/10.55529/jaimlnn.62.106.119},
 note={Publisher PDF states publication 22 October 2026; manual transcription, results not reproduced}
}
''',encoding='utf-8')
    report='''# Part 34 — What the project is testing and what could become a paper

Date: 1 December 2026. Research scope and prior-art audit, not a new prediction experiment.

## The question in plain language

The current numerical study asks whether current engine age/settings/sensors help estimate remaining operating cycles, and how uncertain that estimate should be. I fit small standard ridge regressions and constant baselines to simulated civil turbofan trajectories. A separate set of engines supplies absolute prediction errors used to form intervals. I then evaluate point error, interval coverage and width on other engines. The local language model is not this numerical predictor, and Qwen has not been trained or fine-tuned.

Coverage means the fraction of evaluated outcomes inside their intervals; it is not flight safety, probability of a successful mission, or probability that one particular engine is safe. Wider intervals can cover more outcomes while becoming less useful. A cycle is a dataset operating step; I have not established a conversion to flight hours, fuel, maintenance cost or engine failure probability in service.

The earlier language-interface study is a separate offline experiment on fictional, unarmed metadata instructions. It examined literal evidence, context interpretation and rejection of unsupported inputs. It is not connected to an aircraft, maintenance controller or these regressions. Combining the two strands in a repository does not demonstrate integration.

## Connection to the original aircraft goal

Engine health prediction is relevant to the general subject of aircraft reliability. This project has no evidence that these civil simulated engine results transfer to a fighter engine or aircraft. The numerical study does not model airframe, propulsion physics, energy, navigation, sensor hardware, flight dynamics or autonomous operation. The broader original aspiration remains a motivation, not an achieved system or a defensible whole-aircraft development claim. Public high-level aircraft source work in Parts 25–27 is separate from fitted maintenance models.

I allowed the maintenance pilot to grow without making its limited role clear enough. I should retain the evidence and correct the framing, rather than treat another allocation sweep as progress toward developing an entire unmanned jet.

## Targeted current prior art

P31 already established conformal RUL intervals on C-MAPSS; the earlier Part 28 reading scope remains unchanged. Adding engine-disjoint calibration or an interval around a RUL prediction is not my method contribution.

P34, Das and colleagues (arXiv v1, 30 June 2026), studies fitting/calibration allocation and interval efficiency, with model-dependent theory and examples. I reviewed its introduction and selected regression examples, not its entire proof. Its linear-regression illustration has assumptions different from our weighted, correlated trajectory rows. It blocks an originality claim based simply on exploring split ratios; it does not prove our 40/40 configuration optimal. [Primary source](https://arxiv.org/abs/2606.31600v1).

P35, Domingues and Ather (publisher date 22 October 2026), reports C-MAPSS interval comparisons including ridge, engine-level splits, coverage/width and failure-regime or shift analyses. I reviewed selected methods and data-availability pages. Its capped targets, historical features and terminal evaluation differ from ours, so numerical scores are not directly comparable. Its reported results and code were not reproduced; journal quality was not assessed. The article is prior evidence that average coverage alone and width tradeoffs are already studied, not independent confirmation of our findings. [Primary source](https://doi.org/10.55529/jaimlnn.62.106.119).

This is a targeted overlap check, not an exhaustive systematic review. A different checkpoint, laptop, local model or source dataset configuration does not by itself establish novelty. The absence of an exact matching search result would not prove a new discovery.

## What the actual evidence supports

| Evidence | Supported statement | Unsupported extension |
|---|---|---|
| Frozen parser challenges and saved model outputs | Specific documented failure modes and bounded repairs | General natural-language understanding or operational aircraft authority |
| First and repeated FD001 training splits | Baseline-sensitive errors and sensor signal in this specified simulation setup | A new RUL algorithm or physical fighter-engine accuracy |
| Fixed fitting/calibration budget study | A 40/40 development candidate with an observed coverage/width/error tradeoff | Optimal allocation, a universal coverage repair, or a new splitting theory |
| Predefined official cycle-100 evaluation | Primary 65/70 versus 61/70 coverage, wider intervals and worse RMSE | Whole-fleet guarantee, direct terminal-benchmark superiority, or an untouched test for later tuning |
| Public aircraft literature archive | Source-backed context and explicit model/data gaps | Validated full aircraft, digital twin, onboard computer or simulator |

## Evaluation assumptions that must remain visible

1. Training-development unit lifetimes were inspected before the first split. Model-disjoint data are not investigator-blinded data.
2. Repeated partitions reuse known engines. Ten seed results and repeated test predictions do not multiply the number of independent engines.
3. Changing fitting/calibration allocations changes both sets. The comparison cannot isolate calibration size as the cause.
4. The official cycle-100 rule excludes 30 shorter trajectories. Selection on recording duration can alter the evaluated population; no fleet-wide coverage claim is justified. Eligibility and label reconstruction used future trajectory length for retrospective evaluation, not predictor inputs.
5. Training on many weighted cycles is allowed for the predictor; it does not by itself invalidate split conformal calibration. What needs justification is exchangeability of calibration and the intended evaluation units/scores, especially after selection. No such guarantee has been demonstrated here.
6. Absolute-residual intervals and marginal coverage do not establish maintenance utility. No decision policy, cost model or externally justified acceptable-width threshold has been validated.
7. FD001 official test outcomes have now been examined. Any later adaptation must disclose this access rather than call the same test untouched.
8. An independent arithmetic checker is separately implemented software, not an independent laboratory or a physical validation.

## Paper decision and next gate

The immediate defensible output is a reproducible pilot/evaluation report about simulated maintenance uncertainty. It could contribute learning and transparent replication, but this audit does not establish a publishable original-method claim. I should not write a paper titled as a complete unmanned-fighter development solution using these results.

I retain the current maintenance and language-interface outputs as separate pilot studies. I will not make further adaptive FD001 allocation/model changes simply to improve a score. To return to the original unmanned-aircraft motivation, the next work is problem selection from public, non-weapon aircraft evidence: choose one measurable systems limitation, identify an applicable public dataset/reference model and closest methods, and state a falsifiable hypothesis plus the proposed difference before implementation. Aircraft architecture discussion can provide context, but cannot turn component scores into a whole-system demonstration.

Before another substantial experiment, the proposal must name its data and observation unit, target and checkpoint, closest primary prior art, proposed contribution, computing feasibility, independent evaluation plan and failure criteria. If physical quantities are involved, units, assumptions and applicable reference-system evidence must be explicit. A failed novelty or data gate means revising the question, not manufacturing a discovery or promising publication. Combat targeting and weapon-use implementation remain outside this work.

Compilation should wait until the claim fits the evidence and a contribution survives this gate. No final paper text or final publication title is selected in this batch.
'''
    (ROOT/'03_notes/part_34_scope_and_contribution_audit.md').write_text(report,encoding='utf-8')
    checks=[('new_rul_estimator','not established','Standard ridge and residual conformal intervals; P31 and current code.'),
            ('new_allocation_method','not established','P34 studies allocation; our three configurations are an empirical pilot.'),
            ('frozen_selected_subset_evaluation','completed with limitations','Part 33 frozen evaluation, locally implemented; no independent laboratory replication.'),
            ('fighter_engine_transfer','not established','Simulated civil engine source; no relevant validation data.'),
            ('whole_aircraft_design','not implemented','No validated physical model or integrated system.'),
            ('reproducible_pilot','supported within scope','Protocols, snapshots, outputs and numerical checks archived.'),
            ('publication_readiness','not established','Specific contribution and appropriate independent evaluation still required.')]
    with (ROOT/'04_data/part_34_contribution_gate.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['claim','status','reason']);w.writerows(checks)
    (ROOT/'07_logs/part_34_work_log.md').write_text('''# Part 34 work log

Date: 1 December 2026. Automated research/coding assistance was used to search primary literature, archive sources, inspect selected pages and prepare this scope/contribution audit. No new models were fitted and no new data evaluation was performed.

I responded to the request for an explanation by distinguishing the simulated maintenance study, earlier fictional metadata study and broader aircraft aspiration. I recorded the scope drift rather than claim that component scores demonstrate an unmanned jet. I searched current primary prior art and archived P34/P35 with hashes, original PDFs, UTF-8 page-labelled extraction, manual bibliographic records and targeted reading scope. Three selected pages were rendered using Poppler and visually inspected. Initial console display failed on a cp1252 mathematical symbol; UTF-8 display succeeded without changing source files.

The audit records existing work on conformal RUL, allocation/interval efficiency and maintenance coverage/width limitations. It does not reproduce the new papers' theoretical or numerical results or claim an exhaustive novelty search. No publication guarantee, original-method claim, aircraft transfer or whole-system implementation is established. I retain the current work as separate pilots and set a problem/data/prior-art/contribution gate before more adaptive experiments. The official FD001 test remains already inspected.

I appended two source-register rows, updated index links, checked PDF/extraction metadata, claim paths, bibliography targets, source rendering hashes and preservation of previous evidence before commit/push. Source-register earlier rows and prior study outputs remain unchanged; the append is logged rather than hidden.
''',encoding='utf-8')
    claims=[('R34-01','The current numerical experiment develops a complete unmanned fighter.','Unsupported; simulated civil maintenance pilot only.','03_notes/part_34_scope_and_contribution_audit.md'),
            ('R34-02','Exploring fitting/calibration ratios establishes a new method.','Unsupported; prior theory and methods exist, with different assumptions.','01_sources/papers/P34.pdf'),
            ('R34-03','Coverage/width limitations in conformal turbofan maintenance are previously unknown.','Unsupported; targeted prior paper reports related studies, not independently reproduced here.','01_sources/papers/P35.pdf'),
            ('R34-04','A new publishable contribution is established.','Not established; pilot evidence and contribution gate are distinct.','04_data/part_34_contribution_gate.csv')]
    with (ROOT/'04_data/part_34_claim_ledger.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['id','claim','assessment','evidence_path']);w.writerows(claims)
    p=ROOT.parent/'README.md';t=p.read_text(encoding='utf-8')
    t=t.replace('## Start here\n','## Start here\n\n- [What the project tests, aircraft relevance and contribution gate](UFA_Research/03_notes/part_34_scope_and_contribution_audit.md)\n',1)
    p.write_text(t,encoding='utf-8')
    p=ROOT/'README.md';t=p.read_text(encoding='utf-8');needle='## Current research status — 1 December 2026\n'
    assert needle in t
    t=t.replace(needle,needle+'\nNewest: [Part 34 scope/contribution audit](03_notes/part_34_scope_and_contribution_audit.md) clarifies that current maintenance and metadata studies are separate pilots, not an unmanned-jet implementation. Two additional primary papers overlap allocation and interval-utility questions. A novel contribution remains unestablished; no additional adaptive FD001 fitting was performed. A sourced problem/data/contribution gate precedes further substantial experiments.\n',1)
    p.write_text(t,encoding='utf-8')
    acquisition=json.loads((ROOT/'07_logs/part_34_source_acquisition.json').read_text())
    for row in acquisition['sources']:
        assert hashlib.sha256((ROOT/f"01_sources/papers/{row['id']}.pdf").read_bytes()).hexdigest()==row['sha256']
    assert all((ROOT/c[3]).exists() for c in claims)
    print('Registered two sources and scope/contribution audit; no new fits.')


if __name__=='__main__':main()
