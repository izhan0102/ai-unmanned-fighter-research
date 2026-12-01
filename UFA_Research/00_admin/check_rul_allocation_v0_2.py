"""Independent augmented-least-squares refits and arithmetic checks."""
from pathlib import Path
import csv,hashlib,json,math,statistics,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'00_admin'))
from check_rul_split_robustness_v0_1 import independent_fit,independent_matrix,core
np=core.np
OUT=ROOT/'06_experiments/results/rul_allocation_v0_1'


def close(a,b):
    assert math.isclose(float(a),float(b),rel_tol=1e-9,abs_tol=1e-7),(a,b)


def main():
    freeze=json.loads((ROOT/'00_admin/rul_allocation_freeze_v0_1.json').read_text())
    for name,digest in freeze['sha256'].items():
        for location in [ROOT,OUT/'source_snapshot']:
            assert hashlib.sha256((location/name).read_bytes()).hexdigest()==digest,name
    units,_=core.load_training()
    splits=json.loads((ROOT/'04_data/rul_allocation_v0_1/splits.json').read_text())['allocations']
    models=json.loads((OUT/'fitted_models.json').read_text())
    predictions=list(csv.DictReader((OUT/'predictions.csv').open()))
    records=list(csv.DictReader((OUT/'per_split_metrics.csv').open()))
    old=list(csv.DictReader((ROOT/'06_experiments/results/rul_split_robustness_v0_1/per_split_metrics.csv').open()))
    assert len(predictions)==9000 and len(records)==150 and len(splits)==30
    recomputed=[]
    for split in splits:
        seed,n=split['seed'],split['calibration_size']
        sets=[set(split[k]) for k in ['fit_units','calibration_units','validation_units']]
        assert list(map(len,sets))==[80-n,n,20] and len(set.union(*sets))==100
        for arm,saved in models[f'{seed}_{n}'].items():
            mean,sd,theta,nrows=independent_fit(units,split['fit_units'],arm)
            assert nrows==saved['fit_rows']
            np.testing.assert_allclose(mean,saved['model']['mean'],rtol=1e-12,atol=1e-12)
            np.testing.assert_allclose(sd,saved['model']['scale'],rtol=1e-12,atol=1e-12)
            selected=[r for r in predictions if int(r['seed'])==seed and int(r['calibration_size'])==n and r['arm']==arm]
            assert len(selected)==n+20
            scores=[];v=[]
            for role,key in [('calibration','calibration_units'),('validation','validation_units')]:
                group=[r for r in selected if r['split']==role]
                assert sorted(int(r['unit']) for r in group)==split[key]
                for r in group:
                    u=int(r['unit']);x=independent_matrix(units[u][99:100],arm)
                    z=(x-mean)/sd if x.shape[1] else x
                    p=max(0.,(np.column_stack([np.ones(1),z])@theta).item())
                    y=len(units[u])-100
                    close(p,r['prediction_cycles']);close(y,r['true_rul_cycles'])
                    if role=='calibration':scores.append(abs(y-p))
                    else:v.append((y,p,r))
            # Exact integer ceil(9*(n+1)/10), independent of the production rank function.
            k=(9*(n+1)+9)//10;q=sorted(scores)[k-1]
            assert saved['rank']==k;close(q,saved['radius_cycles'])
            for r in selected:
                p=float(r['prediction_cycles']);y=float(r['true_rul_cycles'])
                close(max(0,p-q),r['lower_cycles']);close(p+q,r['upper_cycles'])
                # Refit q differs by floating-point roundoff at calibration endpoints.
                # Check saved endpoint membership with the original saved radius;
                # independent q and endpoints remain checked to 1e-7 above.
                stored_q=saved['radius_cycles']
                assert (max(0,p-stored_q)<=y<=p+stored_q)==(r['covered']=='True')
            e=[p-y for y,p,_ in v]
            m=dict(rmse_cycles=math.sqrt(statistics.mean(t*t for t in e)),mae_cycles=statistics.mean(abs(t) for t in e),
                bias_cycles=statistics.mean(e),covered_engines=sum(r['covered']=='True' for _,_,r in v),
                empirical_coverage=sum(r['covered']=='True' for _,_,r in v)/20,
                average_interval_width_cycles=statistics.mean(p+q-max(0,p-q) for _,p,_ in v))
            record=next(r for r in records if int(r['seed'])==seed and int(r['calibration_size'])==n and r['arm']==arm)
            for key,value in m.items():close(value,record[key])
            close(q,record['radius_cycles'])
            if n==20:
                prior=next(r for r in old if int(r['seed'])==seed and r['arm']==arm)
                for key,value in m.items():close(value,prior[key])
            recomputed.append(dict(seed=seed,calibration_size=n,arm=arm,**m))
    aggregates=list(csv.DictReader((OUT/'aggregates.csv').open()));assert len(aggregates)==15
    for a in aggregates:
        selected=[r for r in recomputed if r['arm']==a['arm'] and r['calibration_size']==int(a['calibration_size'])]
        for target,key in [('mean_split_rmse_cycles','rmse_cycles'),('mean_coverage','empirical_coverage'),('mean_interval_width_cycles','average_interval_width_cycles')]:
            close(statistics.mean(r[key] for r in selected),a[target])
        close(min(r['empirical_coverage'] for r in selected),a['minimum_coverage'])
        assert sum(r['empirical_coverage']<.9 for r in selected)==int(a['splits_below_nominal'])
    paired=list(csv.DictReader((OUT/'paired_deltas.csv').open()));assert len(paired)==100
    for p in paired:
        group=[r for r in recomputed if r['seed']==int(p['seed']) and r['arm']==p['arm']]
        base=next(r for r in group if r['calibration_size']==20)
        other=next(r for r in group if r['calibration_size']==int(p['calibration_size']))
        for target,key in [('delta_rmse_cycles','rmse_cycles'),('delta_coverage','empirical_coverage'),('delta_width_cycles','average_interval_width_cycles')]:
            close(other[key]-base[key],p[target])
    exposure={u for s in splits for u in s['validation_units']};assert len(exposure)==87
    test=subprocess.run([sys.executable,'-m','unittest','test_rul_allocation_v0_1','test_rul_checkpoint_v0_1'],cwd=ROOT/'06_experiments',capture_output=True,text=True)
    assert test.returncode==0,test.stderr
    report=dict(passed=True,independent_refits=150,verified_predictions=9000,baseline_metric_groups_reproduced=50,
        paired_deltas=100,aggregate_rows=15,unique_validation_units=87,tests=test.stderr,
        limits='Arithmetic/refit checks do not establish independence, causal mechanism, physical transfer or novelty.')
    (ROOT/'07_logs/part_32_allocation_checks.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
