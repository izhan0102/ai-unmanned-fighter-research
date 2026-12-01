"""Present every allocation and arm; no estimator selection or tuning."""
from pathlib import Path
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    out=ROOT/'06_experiments/results/rul_allocation_v0_1'
    rows=list(csv.DictReader((out/'per_split_metrics.csv').open()))
    aggregate=list(csv.DictReader((out/'aggregates.csv').open()))
    paired=list(csv.DictReader((out/'paired_deltas.csv').open()))
    fig,axes=plt.subplots(3,3,figsize=(13,9))
    arms=['age_sensors','constant','checkpoint_constant']
    metrics=[('rmse_cycles','RMSE (cycles)','mean_split_rmse_cycles'),('empirical_coverage','Observed coverage','mean_coverage'),
             ('average_interval_width_cycles','Interval width (cycles)','mean_interval_width_cycles')]
    for i,arm in enumerate(arms):
        for j,(metric,label,amean) in enumerate(metrics):
            ax=axes[i,j]
            for seed in sorted({r['seed'] for r in rows}):
                values=[next(float(r[metric]) for r in rows if r['seed']==seed and r['arm']==arm and int(r['calibration_size'])==n) for n in (20,40,60)]
                ax.plot([20,40,60],values,'o-',color='0.65',alpha=.55,markersize=3,linewidth=.7)
            means=[next(float(r[amean]) for r in aggregate if r['arm']==arm and int(r['calibration_size'])==n) for n in (20,40,60)]
            ax.plot([20,40,60],means,'o-',color='#a31a28',linewidth=2,label='Mean of 10 splits')
            if j==1:
                ax.axhline(.9,color='#246089',linestyle='--',linewidth=1,label='Nominal 90%')
                ax.set_ylim(.55,1.025)
            ax.set_xticks([20,40,60]);ax.grid(alpha=.15)
            if i==0:ax.set_title(label)
            if j==0:ax.set_ylabel(arm.replace('_',' '))
            if i==2:ax.set_xlabel('Calibration engines (fit = 80 minus calibration)')
    axes[0,1].legend(fontsize=8,loc='lower left')
    fig.suptitle('Fixed validation engines; fitting and calibration allocation change together',fontsize=13)
    fig.text(.5,.012,'Ten overlapping partitions of known simulated FD001 engines; thin lines = individual seeds. No independent confirmation.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.035,1,.965])
    fd=ROOT/'05_figures/rul_allocation_v0_1';fd.mkdir(parents=True,exist_ok=True)
    fig.savefig(fd/'allocation_tradeoffs.png',dpi=160);fig.savefig(fd/'allocation_tradeoffs.svg');plt.close(fig)
    (fd/'plot_data.json').write_text(json.dumps(dict(per_split=rows,aggregate=aggregate),indent=2))
    (fd/'provenance.json').write_text(json.dumps({'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'inputs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [out/'per_split_metrics.csv',out/'aggregates.csv']}},indent=2))
    header='| Arm | Fit / calibration | Mean RMSE (cycles) | Mean coverage | Minimum coverage | Splits below 90% | Mean width (cycles) |\n|---|---:|---:|---:|---:|---:|---:|\n'
    table=header+'\n'.join(f"| {r['arm']} | {r['fit_engines']} / {r['calibration_size']} | {float(r['mean_split_rmse_cycles']):.2f} | {float(r['mean_coverage']):.1%} | {float(r['minimum_coverage']):.0%} | {r['splits_below_nominal']} / 10 | {float(r['mean_interval_width_cycles']):.2f} |" for r in aggregate)
    combined=[r for r in paired if r['arm']=='age_sensors' and r['calibration_size']=='40']
    counts={key:sum(float(r[key])>1e-12 for r in combined) for key in ['delta_rmse_cycles','delta_coverage','delta_width_cycles']}
    report='''# Part 32 — Fixed-budget fitting and calibration allocations

Date: 1 December 2026. I froze the protocol, code and all 30 allocations before these fits. The question was informed by previous outcomes, so this is a development experiment on known simulated civil-engine data. It does not establish transfer to unmanned aircraft.

## Design and complete results

I retained the ten seeds, all five arms, fixed cycle-100 checkpoint, original regression/standardisation/interval methods and nominal 90% calibration rule. Within each seed the same 20 validation engines are used. Calibration grows by moving predefined engines out of fitting: 60/20/20, 40/40/20, 20/60/20. Thus the experiment changes both fitting and calibration data and cannot isolate a pure causal effect of calibration-set size. All assignments were frozen without looking at the new results.

'''+table+'''

The combined arm at 40/40 has 94.5% mean observed coverage and minimum 90% (18/20). At 60/20 it had 92% mean and minimum 60%. Mean RMSE rises from 38.96 to 39.09 cycles and mean interval width rises from 139.36 to 141.62 cycles. At 20/60 mean coverage returns to 92% and minimum falls to 80%; three splits fall below 90%. The constant baselines do not show a universal coverage improvement as calibration grows. More calibration data is therefore not a demonstrated general repair in this experiment.

The 40/40 combined configuration is a candidate for further evaluation, not a selected or independently confirmed solution. It was one of three allocations examined on the same known dataset. I have not tuned a radius against validation outcomes, nor overwritten any original result. Per-seed metrics and paired differences retain unfavorable comparisons. The figure shows every seed for the combined arm and both constant baselines; the machine-readable table retains the sensor-only and age-only arms too.

## Verification and a verifier correction

I fitted 150 predictors and saved 9,000 calibration/validation prediction rows. Fifty fits are exact repetitions of the original 60/20 allocation, not 50 new independent model discoveries. Independent augmented-least-squares refits checked all 150 models and predictions, 15 aggregate rows and 100 paired contrasts. The 50 baseline metric groups reproduced the earlier results. Three allocation/rank tests and eight retained core tests passed both before fitting and during verification.

The first frozen verifier failed an exact coverage-boolean comparison because independently refitted calibration radii differ by floating-point roundoff at interval endpoints. I preserved that verifier in the freeze and source snapshot, and added version 0.2. It retains independent numerical refit/radius/endpoint checks with explicit tolerances, and verifies exact saved coverage membership using the original saved prediction and radius. Version 0.2 passed. No production model, split or result was changed to obtain that pass. The correction and checker hash are logged.

Only 87 distinct validation engines occur across the repeated partitions. Each allocation has 200 validation appearances per arm; 600 appearances across allocations are not 600 independent engines. No population significance test or per-engine guarantee follows. Mean RMSE is the mean of ten per-split RMSE values. Nominal marginal coverage does not guarantee each finite validation group reaches 90%. The experiment is not a new estimator or a novelty result.

## Research decision

I will retain the 40/40 allocation as a development candidate and the original allocation as a mandatory comparator. Before claiming a repair, the next protocol must address evaluation on data not used to choose this allocation, without hiding reuse or changing methods after evaluation. Any additional operating-condition or dataset study must first justify compatible labels, features and assumptions; a different subset is not automatically fighter-engine evidence. A paper contribution and independent evaluation remain open. Compilation should wait.

No Qwen training, official-test access, flight dynamics, aircraft control or targeting work occurred in this batch. This is a maintenance uncertainty study within the broader literature project.

Artifacts: `00_admin/rul_allocation_protocol_v0_1.md` and freeze; `04_data/rul_allocation_v0_1/splits.json`; `06_experiments/results/rul_allocation_v0_1` (all models, predictions, metrics, deltas and frozen source copies); `05_figures/rul_allocation_v0_1`; `07_logs/part_32_allocation_checks.json` and verifier-correction log.
'''
    report+=f"\nFor the combined 40/40 versus 60/20 paired comparisons, RMSE increased in {counts['delta_rmse_cycles']}/10 splits, coverage increased in {counts['delta_coverage']}/10, and width increased in {counts['delta_width_cycles']}/10. These counts describe overlapping partitions, not independent successes.\n"
    (ROOT/'03_notes/part_32_calibration_allocation_tradeoffs.md').write_text(report,encoding='utf-8')
    print(table)


if __name__=='__main__':main()
