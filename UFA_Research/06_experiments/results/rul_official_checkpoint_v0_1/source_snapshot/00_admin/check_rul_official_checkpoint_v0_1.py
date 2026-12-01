"""Verify frozen-model official-test predictions without production prediction code."""
from pathlib import Path
import csv,hashlib,io,json,math,statistics,subprocess,sys,zipfile
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import numpy as np
OUT=ROOT/'06_experiments/results/rul_official_checkpoint_v0_1'


def close(a,b):assert math.isclose(float(a),float(b),rel_tol=1e-9,abs_tol=1e-7),(a,b)


def main():
    freeze=json.loads((ROOT/'00_admin/rul_official_checkpoint_freeze_v0_1.json').read_text())
    for name,digest in freeze['sha256'].items():
        for loc in [ROOT,OUT/'source_snapshot']:assert hashlib.sha256((loc/name).read_bytes()).hexdigest()==digest
    audit=json.loads((ROOT/'07_logs/part_27_dataset_audit.json').read_text())
    blob=(ROOT.parent/audit['local_zip']).read_bytes();assert hashlib.sha256(blob).hexdigest()==audit['sha256']
    with zipfile.ZipFile(io.BytesIO(blob)) as z:inner=z.read(next(n for n in z.namelist() if n.endswith('CMAPSSData.zip')))
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        raw=z.read('test_FD001.txt');lab=z.read('RUL_FD001.txt')
    x=np.loadtxt(io.BytesIO(raw));y=np.loadtxt(io.BytesIO(lab))
    units={int(u):x[x[:,0]==u] for u in np.unique(x[:,0])}
    inventory=list(csv.DictReader((OUT/'test_inventory.csv').open()))
    assert len(inventory)==100
    eligible=[];labels={}
    for row in inventory:
        u=int(row['unit']);rows=units[u];end=int(rows[-1,1]);close(end,row['last_recorded_cycle'])
        close(y[u-1],row['terminal_rul_cycles'])
        assert (end>=100)==(row['eligible']=='True')
        if end>=100:
            eligible.append(u);labels[u]=float(y[u-1]+end-100);close(labels[u],row['cycle100_rul_cycles'])
        else:assert row['cycle100_rul_cycles']==''
    pred=list(csv.DictReader((OUT/'predictions.csv').open()))
    records=list(csv.DictReader((OUT/'per_model_metrics.csv').open()))
    models=json.loads((ROOT/'06_experiments/results/rul_allocation_v0_1/fitted_models.json').read_text())
    assert len(records)==150 and len(pred)==150*len(eligible)
    recomputed=[]
    for r in records:
        seed,n,arm=int(r['seed']),int(r['calibration_size']),r['arm']
        saved=models[f'{seed}_{n}'][arm];model=saved['model'];q=saved['radius_cycles']
        group=[p for p in pred if int(p['seed'])==seed and int(p['calibration_size'])==n and p['arm']==arm]
        assert sorted(int(p['unit']) for p in group)==sorted(eligible)
        errors=[];width=[];covered=0;late=0
        for p in group:
            u=int(p['unit']);observed=units[u][99];assert observed[1]==100
            if arm in ['constant','checkpoint_constant']:values=[]
            elif arm=='age':values=observed[1:2]
            elif arm=='sensors':values=observed[2:26]
            else:assert arm=='age_sensors';values=observed[1:26]
            point=max(0.,model['intercept']+math.fsum((float(v)-mu)/sd*b for v,mu,sd,b in zip(values,model['mean'],model['scale'],model['coefficients'])))
            close(point,p['prediction_cycles']);close(labels[u],p['true_rul_cycles'])
            close(max(0,point-q),p['lower_cycles']);close(point+q,p['upper_cycles'])
            # Saved endpoint comparisons retain original floating-point membership.
            low,high=float(p['lower_cycles']),float(p['upper_cycles'])
            good=low<=labels[u]<=high;assert good==(p['covered']=='True');covered+=good
            e=float(p['prediction_cycles'])-labels[u];errors.append(e);late+=e>0;width.append(high-low)
        m=dict(rmse_cycles=math.sqrt(statistics.mean(e*e for e in errors)),mae_cycles=statistics.mean(abs(e) for e in errors),
            bias_cycles=statistics.mean(errors),covered_engines=covered,empirical_coverage=covered/len(group),
            average_interval_width_cycles=statistics.mean(width),late_prediction_count=late,engines=len(group))
        for key,value in m.items():close(value,r[key])
        recomputed.append(dict(seed=seed,calibration_size=n,arm=arm,**m))
    aggregate=list(csv.DictReader((OUT/'aggregates.csv').open()));assert len(aggregate)==15
    for a in aggregate:
        group=[r for r in recomputed if r['arm']==a['arm'] and r['calibration_size']==int(a['calibration_size'])]
        for target,key in [('mean_model_rmse_cycles','rmse_cycles'),('mean_model_coverage','empirical_coverage'),('mean_model_width_cycles','average_interval_width_cycles')]:
            close(statistics.mean(r[key] for r in group),a[target])
        close(min(r['empirical_coverage'] for r in group),a['minimum_model_coverage'])
    paired=list(csv.DictReader((OUT/'paired_deltas.csv').open()));assert len(paired)==100
    for p in paired:
        group=[r for r in recomputed if r['seed']==int(p['seed']) and r['arm']==p['arm']]
        base=next(r for r in group if r['calibration_size']==20);other=next(r for r in group if r['calibration_size']==int(p['calibration_size']))
        for target,key in [('delta_rmse_cycles','rmse_cycles'),('delta_coverage','empirical_coverage'),('delta_width_cycles','average_interval_width_cycles')]:
            close(other[key]-base[key],p[target])
    summary=json.loads((OUT/'summary.json').read_text());assert summary['eligible_test_units']==len(eligible)
    assert summary['excluded_test_units']==100-len(eligible) and summary['models_evaluated']==150 and summary['prediction_rows']==len(pred)
    assert summary['source_member_hashes']=={'test_FD001.txt':hashlib.sha256(raw).hexdigest(),'RUL_FD001.txt':hashlib.sha256(lab).hexdigest()}
    for name,n in [('primary',40),('original_allocation_comparator',20)]:
        record=next(r for r in recomputed if r['seed']==20261202 and r['calibration_size']==n and r['arm']=='age_sensors')
        for key,value in record.items():
            if key=='arm':assert value==summary[name][key]
            else:close(value,summary[name][key])
    tests=subprocess.run([sys.executable,'-m','unittest','test_rul_official_checkpoint_v0_1','test_rul_checkpoint_v0_1'],cwd=ROOT/'06_experiments',capture_output=True,text=True)
    assert tests.returncode==0,tests.stderr
    report=dict(passed=True,frozen_models=150,predictions_verified=len(pred),eligible_units=len(eligible),excluded_units=100-len(eligible),
        tests=tests.stderr,new_fits=0,limits='Arithmetic checks, not independent research replication or fleet-wide coverage assurance.')
    (ROOT/'07_logs/part_33_official_checkpoint_checks.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
