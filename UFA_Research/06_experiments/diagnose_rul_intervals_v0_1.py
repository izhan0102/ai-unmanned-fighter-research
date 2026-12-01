"""Post-result, descriptive civil-maintenance interval audit; no model changes."""
from pathlib import Path
import csv
import hashlib
import json
import math
import statistics as st
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / '.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import rul_checkpoint_core_v0_1 as core


def run():
    inputs = json.loads((ROOT/'00_admin/rul_interval_diagnostic_inputs_v0_1.json').read_text())
    for name, digest in inputs.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest() == digest, name
    source = ROOT/'06_experiments/results/rul_split_robustness_v0_1'
    models = json.loads((source/'fitted_models.json').read_text())
    rows = list(csv.DictReader((source/'predictions.csv').open(newline='')))
    assert len(rows) == 2000
    groups = {}
    for row in rows:
        row = dict(row)
        for key in ['true_rul_cycles','prediction_cycles','signed_error_cycles','lower_cycles','upper_cycles']:
            row[key] = float(row[key])
        assert math.isclose(row['prediction_cycles']-row['true_rul_cycles'], row['signed_error_cycles'], abs_tol=1e-10)
        groups.setdefault((int(row['seed']), row['arm']), []).append(row)
    results = []
    for (seed, arm), group in sorted(groups.items()):
        cal = [r for r in group if r['split']=='calibration']
        val = [r for r in group if r['split']=='validation']
        assert len(cal)==len(val)==20
        scores = sorted(abs(r['signed_error_cycles']) for r in cal)
        q = scores[18]
        assert math.isclose(q, models[str(seed)][arm]['radius_cycles'], abs_tol=1e-10)
        covered = low = high = 0
        for row in group:
            truth, pred = row['true_rul_cycles'], row['prediction_cycles']
            assert math.isclose(row['lower_cycles'], max(0, pred-q), abs_tol=1e-10)
            assert math.isclose(row['upper_cycles'], pred+q, abs_tol=1e-10)
            assert (row['lower_cycles'] <= truth <= row['upper_cycles']) == (row['covered']=='True')
        for row in val:
            low += row['true_rul_cycles'] < row['lower_cycles']
            high += row['true_rul_cycles'] > row['upper_cycles']
            covered += row['covered']=='True'
        assert covered+low+high==20
        results.append(dict(seed=seed,arm=arm,radius_cycles=q,calibration_mae_cycles=st.mean(scores),
            validation_mae_cycles=st.mean(abs(r['signed_error_cycles']) for r in val),
            validation_hindsight_rank19_radius_cycles=sorted(abs(r['signed_error_cycles']) for r in val)[18],
            covered=covered,truth_below_interval=low,truth_above_interval=high,
            calibration_mean_rul=st.mean(r['true_rul_cycles'] for r in cal),
            validation_mean_rul=st.mean(r['true_rul_cycles'] for r in val)))
    weak = next(r for r in results if r['seed']==20261209 and r['arm']=='age_sensors')
    weakrows = groups[(20261209,'age_sensors')]
    # Only cycle-100 observed features enter this comparison. Source loader verifies hashes.
    units, _ = core.load_training()
    model = models['20261209']['age_sensors']['model']
    features = []
    for j, name in enumerate(model['feature_names']):
        means = {}
        for split in ['calibration','validation']:
            ids = [int(r['unit']) for r in weakrows if r['split']==split]
            observed, _ = core.checkpoint_rows(units, ids)
            x, names = core.features(observed, 'age_sensors')
            assert names == model['feature_names']
            means[split] = float(x[:,j].mean())
        features.append(dict(feature=name, calibration_mean=means['calibration'],validation_mean=means['validation'],
            mean_difference_in_fitted_scale=(means['validation']-means['calibration'])/model['scale'][j]))
    out = ROOT/'06_experiments/results/rul_interval_diagnostic_v0_1'
    out.mkdir(parents=True,exist_ok=True)
    def save_csv(name, data):
        with (out/name).open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=list(data[0])); w.writeheader(); w.writerows(data)
    save_csv('all_split_diagnostics.csv',results)
    save_csv('weakest_split_engines.csv',weakrows)
    save_csv('weakest_split_feature_means.csv',features)
    summary = dict(scope='Post-result diagnostic; no refitting or coverage repair; overlapping internal splits',
        groups_checked=len(results),predictions_checked=len(rows),weakest_combined_split=weak,
        source_hashes=inputs,oracle_warning='Validation rank-19 radii use outcomes and are not deployable calibrated radii.')
    (out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    figdir=ROOT/'05_figures/rul_interval_diagnostic_v0_1'; figdir.mkdir(parents=True,exist_ok=True)
    selected=[r for r in results if r['arm']=='age_sensors']
    fig, ax=plt.subplots(figsize=(10,5))
    x=list(range(10))
    ax.plot(x,[r['radius_cycles'] for r in selected],'o-',label='Calibration rank-19 radius (used)')
    ax.plot(x,[r['validation_hindsight_rank19_radius_cycles'] for r in selected],'s--',label='Validation rank-19 radius (hindsight only)')
    ax.set_xticks(x,[str(r['seed']) for r in selected],rotation=45,ha='right')
    ax.set_ylabel('Absolute residual radius (engine cycles)')
    ax.set_title('Combined age + sensors: all ten existing partitions')
    ax.legend(fontsize=9); ax.grid(alpha=.2)
    fig.text(.5,.01,'Post-result diagnostic; reused simulated engines; validation radii are not a proposed fix.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.05,1,1]); fig.savefig(figdir/'calibration_validation_radii.png',dpi=160)
    fig.savefig(figdir/'calibration_validation_radii.svg'); plt.close(fig)
    (figdir/'provenance.json').write_text(json.dumps({'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'data_sha256':hashlib.sha256((out/'all_split_diagnostics.csv').read_bytes()).hexdigest()},indent=2)+'\n')
    print(json.dumps(summary,indent=2))


if __name__=='__main__':
    run()
