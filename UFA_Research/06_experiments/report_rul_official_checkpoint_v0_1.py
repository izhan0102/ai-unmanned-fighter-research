"""Report the predefined primary comparison and all frozen-model sensitivities."""
from pathlib import Path
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    out=ROOT/'06_experiments/results/rul_official_checkpoint_v0_1'
    summary=json.loads((out/'summary.json').read_text())
    rows=list(csv.DictReader((out/'predictions.csv').open()))
    metrics=list(csv.DictReader((out/'per_model_metrics.csv').open()))
    aggregate=list(csv.DictReader((out/'aggregates.csv').open()))
    fig,axes=plt.subplots(2,2,figsize=(13,9))
    for ax,n in zip(axes[0],(20,40)):
        group=sorted([r for r in rows if r['arm']=='age_sensors' and int(r['seed'])==20261202 and int(r['calibration_size'])==n],key=lambda r:int(r['unit']))
        x=[int(r['unit']) for r in group];truth=[float(r['true_rul_cycles']) for r in group]
        point=[float(r['prediction_cycles']) for r in group];lo=[float(r['lower_cycles']) for r in group];hi=[float(r['upper_cycles']) for r in group]
        ax.vlines(x,lo,hi,color='#257c94',alpha=.4,linewidth=1)
        ax.scatter(x,point,s=10,color='#257c94',label='Frozen prediction and interval')
        ax.scatter(x,truth,s=13,color='#a32636',marker='x',label='Reconstructed outcome')
        ax.set_title(f'Primary seed 20261202: fit {80-n} / calibration {n}')
        ax.set_xlabel('Official test unit ID (70 eligible units)');ax.set_ylabel('Remaining cycles at cycle 100')
        ax.grid(alpha=.15);ax.legend(fontsize=8)
    max_y=max(ax.get_ylim()[1] for ax in axes[0])
    for ax in axes[0]:ax.set_ylim(0,max_y)
    for n,color in [(20,'#257c94'),(40,'#a32636'),(60,'#767136')]:
        g=sorted([r for r in metrics if r['arm']=='age_sensors' and int(r['calibration_size'])==n],key=lambda r:int(r['seed']))
        axes[1,0].plot(range(1,11),[float(r['empirical_coverage']) for r in g],'o-',label=f'Calibration {n}',color=color)
        axes[1,1].plot(range(1,11),[float(r['average_interval_width_cycles']) for r in g],'o-',label=f'Calibration {n}',color=color)
    axes[1,0].axhline(.9,color='black',linestyle='--',linewidth=1,label='Nominal 90%')
    axes[1,0].set_ylabel('Coverage on the same 70 test engines');axes[1,0].set_ylim(.65,1.02)
    axes[1,1].set_ylabel('Mean interval width (cycles)')
    for ax in axes[1]:
        ax.set_xticks(range(1,11));ax.set_xlabel('Frozen seed index (20261202 through 20261211)');ax.grid(alpha=.15);ax.legend(fontsize=8)
    fig.suptitle('Official simulated FD001 test: fixed cycle 100, selected eligible subset',fontsize=13)
    fig.text(.5,.012,'Thirty shorter trajectories excluded. Models share test units; no independent repeated-test sample or aircraft guarantee.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.035,1,.965])
    fd=ROOT/'05_figures/rul_official_checkpoint_v0_1';fd.mkdir(parents=True,exist_ok=True)
    fig.savefig(fd/'official_checkpoint_results.png',dpi=160);fig.savefig(fd/'official_checkpoint_results.svg');plt.close(fig)
    (fd/'provenance.json').write_text(json.dumps({'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'inputs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [out/'predictions.csv',out/'per_model_metrics.csv',out/'summary.json']}},indent=2))
    header='| Arm | Calibration engines | Mean model RMSE | Mean model coverage | Minimum model coverage | Mean width |\n|---|---:|---:|---:|---:|---:|\n'
    table=header+'\n'.join(f"| {r['arm']} | {r['calibration_size']} | {float(r['mean_model_rmse_cycles']):.2f} | {float(r['mean_model_coverage']):.1%} | {float(r['minimum_model_coverage']):.1%} | {float(r['mean_model_width_cycles']):.2f} |" for r in aggregate)
    report='''# Part 33 — Frozen-model official FD001 checkpoint evaluation

Date: 1 December 2026. This is the first numerical evaluation of official FD001 test features and RUL labels in this project. The archive had previously been CRC/source checked; prior training-development analyses did not load numerical official test values. I saved a protocol, synthetic tests, input/code hashes and configuration before test access. This is a local frozen analysis, not external preregistration or independent laboratory replication.

## Primary result: improvement with a substantial tradeoff

The predefined primary combined age/sensor model uses seed 20261202 and the 40-fit/40-calibration allocation. The comparator uses the same seed and arm with 60-fit/20-calibration. I did not choose a favorable test seed or refit any predictor.

| Metric | Original 60/20 | Candidate 40/40 |
|---|---:|---:|
| Eligible engines | 70 | 70 |
| Covered engines | 61 / 70 | 65 / 70 |
| Observed coverage | 87.14% | 92.86% |
| RMSE, cycles | 42.49 | 44.46 |
| MAE, cycles | 33.50 | 32.91 |
| Mean signed error, cycles | -5.22 | -13.29 |
| Mean interval width, cycles | 111.93 | 151.81 |

The primary candidate covers four more engines but has about 35.6% wider mean intervals and worse RMSE. MAE is slightly lower; that does not cancel the RMSE tradeoff. Negative mean signed error means predicted remaining life is lower on average in this subset. No operational cost function has established that either tradeoff is useful. This is not a complete coverage repair.

## Eligibility and label reconstruction

The source README states that test RUL is supplied at the final recorded cycle. I used terminal RUL plus final recorded cycle minus 100 to reconstruct the evaluation label at cycle 100. Prediction features are exclusively the observed cycle-100 settings/sensors (and cycle for relevant arms). Labels, final trajectory length and later sensor rows do not enter predictors. Synthetic tests explicitly check this separation. Engine IDs are local identifiers within each source split, not cross-split matches.

Seventy of 100 test trajectories include cycle 100. Thirty shorter trajectories are excluded by the rule frozen before numerical access; every unit's eligibility is recorded. This selection depends on recording duration and need not preserve exchangeability with the training calibration engines. Consequently these results are about the eligible test subset, not the entire simulated fleet or a conformal guarantee after selection. This is not the standard last-recorded-cycle benchmark, so published terminal-RUL scores are not directly comparable. Raw source labels are used as supplied, without a new cap.

## All frozen-model sensitivities

The following means and minima run over ten already-fitted models per arm/allocation, all evaluated on the same 70 test engines. They are not independent test samples, ensemble predictions or population confidence statements. RMSE and width are in cycles.

'''+table+'''

For the combined 40/40 arm, mean model coverage is 91.71%, but minimum model coverage is 88.57% (62/70). The development minimum of 90% across splits therefore does not hold for every frozen model on this test subset. The original 60-fit/20-calibration arm has mean model coverage 90.29% and minimum 74.29%. Increasing calibration to 60 still does not establish a general remedy. All unfavorable seed and arm outcomes remain in the saved outputs; no test-based seed selection or adjustment followed.

## Verification and research decision

No new models were fitted. All 150 frozen predictors were evaluated once, producing 10,500 prediction rows. An independently implemented arithmetic checker reproduced label reconstruction, eligibility, every prediction/bound/coverage membership, all 150 metric rows, 15 aggregate rows, 100 paired allocation differences and the primary summary. Ten live and snapshot input hashes matched. Three new synthetic tests plus eight retained core tests passed before test access and during verification; these reruns are the same 11 tests, not 22 independent checks. The figure was visually inspected. Checks establish numerical consistency, not physical transfer or independent scientific replication.

I retain evidence of a coverage/width/error tradeoff rather than claim a solved limitation. The 40/40 candidate has completed one predefined selected-subset comparison with mixed outcomes, while sensitivity across seeds remains. The official FD001 test labels are now inspected and must never again be described as untouched in adaptive follow-up. Further modifications require a new defensible evaluation plan and explicit disclosure of this reuse. A new estimator, a publishable novel contribution, realistic fighter-engine dynamics and aircraft capability remain unestablished. Qwen was not trained or used for numerical prediction.

Source: unchanged dataset README `02_extractions/S18_readme.txt`, source ZIP URL/hash in `07_logs/part_27_dataset_audit.json`; numerical test member hashes in this result summary. Raw ZIP remains an ignored local dependency. Saved outputs include only the documented derived inventory/predictions, source hashes and reproducibility code; no new redistribution-rights claim is made.

Artifacts: `00_admin/rul_official_checkpoint_protocol_v0_1.md` and freeze; `06_experiments/results/rul_official_checkpoint_v0_1`; `05_figures/rul_official_checkpoint_v0_1`; `07_logs/part_33_official_checkpoint_checks.json`.
'''
    (ROOT/'03_notes/part_33_official_checkpoint_evaluation.md').write_text(report,encoding='utf-8')
    print('Saved complete report and four-panel figure.')


if __name__=='__main__':main()
