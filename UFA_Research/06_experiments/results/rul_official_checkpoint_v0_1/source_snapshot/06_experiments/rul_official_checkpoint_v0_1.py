"""One-time frozen-model evaluation on eligible official simulated test units."""
import csv,hashlib,io,json,platform,zipfile
from rul_checkpoint_core_v0_1 import ROOT,np,features,predict,intervals,metrics

OUT=ROOT/'06_experiments/results/rul_official_checkpoint_v0_1'


def checkpoint_record(rows,terminal_rul,cycle=100):
    """Outcomes reconstruct labels only; observed features come from cycle 100."""
    if rows.ndim!=2 or rows.shape[1]!=26 or not len(rows):raise ValueError('Invalid trajectory')
    if not np.isfinite(rows).all() or not np.isfinite(terminal_rul) or terminal_rul<0:raise ValueError('Invalid values')
    if not np.array_equal(rows[:,1],np.arange(1,len(rows)+1)):raise ValueError('Noncontiguous cycles')
    if len(rows)<cycle:return None
    observed=rows[cycle-1:cycle].copy()
    truth=float(terminal_rul+len(rows)-cycle)
    return observed,truth


def load_test():
    audit=json.loads((ROOT/'07_logs/part_27_dataset_audit.json').read_text())
    data=(ROOT.parent/audit['local_zip']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==audit['sha256']
    with zipfile.ZipFile(io.BytesIO(data)) as outer:
        inner=outer.read(next(n for n in outer.namelist() if n.endswith('CMAPSSData.zip')))
    with zipfile.ZipFile(io.BytesIO(inner)) as z:
        raw=z.read('test_FD001.txt');labels=z.read('RUL_FD001.txt')
    matrix=np.loadtxt(io.BytesIO(raw));rul=np.loadtxt(io.BytesIO(labels))
    assert matrix.ndim==2 and matrix.shape[1]==26 and np.isfinite(matrix).all()
    assert np.array_equal(np.unique(matrix[:,0]),np.arange(1,101)) and rul.shape==(100,)
    assert np.isfinite(rul).all() and np.all(rul>=0)
    units={u:matrix[matrix[:,0]==u].copy() for u in range(1,101)}
    return units,rul,{'test_FD001.txt':hashlib.sha256(raw).hexdigest(),'RUL_FD001.txt':hashlib.sha256(labels).hexdigest()}


def main():
    if OUT.exists():raise RuntimeError('Refusing to overwrite official-test evaluation')
    freeze=json.loads((ROOT/'00_admin/rul_official_checkpoint_freeze_v0_1.json').read_text())
    for name,digest in freeze['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    OUT.mkdir(parents=True)
    # This config is saved before numerical test values are read.
    (OUT/'config_before_test_access.json').write_text(json.dumps(dict(date='2026-12-01',freeze=freeze,numpy=np.__version__,
        python=platform.python_version(),primary_seed=20261202,primary_arm='age_sensors',primary_calibration_size=40,
        fitted_predictors=0,qwen_training=False,eligibility='test trajectory includes cycle 100',scope='Official simulated FD001 test subset; frozen already-fitted models'),indent=2))
    for name in freeze['sha256']:
        p=OUT/'source_snapshot'/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes((ROOT/name).read_bytes())
    units,labels,hashes=load_test()
    inventory=[];observed=[];truth=[];ids=[]
    for u,rows in units.items():
        record=checkpoint_record(rows,float(labels[u-1]))
        inventory.append(dict(unit=u,last_recorded_cycle=len(rows),eligible=record is not None,
            terminal_rul_cycles=float(labels[u-1]),cycle100_rul_cycles=record[1] if record is not None else ''))
        if record is not None:
            x,y=record;ids.append(u);observed.append(x[0]);truth.append(y)
    assert len(ids)>0
    observed=np.array(observed);truth=np.array(truth)
    models=json.loads((ROOT/'06_experiments/results/rul_allocation_v0_1/fitted_models.json').read_text())
    records=[];predictions=[]
    for key,arms in models.items():
        seed,n=map(int,key.split('_'))
        for arm,saved in arms.items():
            x,_=features(observed,'constant' if arm=='checkpoint_constant' else arm)
            point=predict(saved['model'],x);lo,hi=intervals(point,saved['radius_cycles'])
            records.append(dict(seed=seed,calibration_size=n,arm=arm,**metrics(truth,point,lo,hi)))
            for u,y,p,l,h in zip(ids,truth,point,lo,hi):
                predictions.append(dict(seed=seed,calibration_size=n,arm=arm,unit=u,true_rul_cycles=float(y),
                    prediction_cycles=float(p),lower_cycles=float(l),upper_cycles=float(h),covered=bool(l<=y<=h)))
    aggregate=[];paired=[]
    for arm in ['constant','age','sensors','age_sensors','checkpoint_constant']:
        for n in (20,40,60):
            group=[r for r in records if r['arm']==arm and r['calibration_size']==n]
            aggregate.append(dict(arm=arm,calibration_size=n,mean_model_rmse_cycles=float(np.mean([r['rmse_cycles'] for r in group])),
                mean_model_coverage=float(np.mean([r['empirical_coverage'] for r in group])),minimum_model_coverage=min(r['empirical_coverage'] for r in group),
                mean_model_width_cycles=float(np.mean([r['average_interval_width_cycles'] for r in group]))))
    for seed in range(20261202,20261212):
        for arm in ['constant','age','sensors','age_sensors','checkpoint_constant']:
            group=[r for r in records if r['seed']==seed and r['arm']==arm]
            base=next(r for r in group if r['calibration_size']==20)
            for n in (40,60):
                other=next(r for r in group if r['calibration_size']==n)
                paired.append(dict(seed=seed,arm=arm,calibration_size=n,delta_rmse_cycles=other['rmse_cycles']-base['rmse_cycles'],
                    delta_coverage=other['empirical_coverage']-base['empirical_coverage'],
                    delta_width_cycles=other['average_interval_width_cycles']-base['average_interval_width_cycles']))
    for name,rows in [('test_inventory.csv',inventory),('per_model_metrics.csv',records),('predictions.csv',predictions),('aggregates.csv',aggregate),('paired_deltas.csv',paired)]:
        with (OUT/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    primary=next(r for r in records if r['seed']==20261202 and r['calibration_size']==40 and r['arm']=='age_sensors')
    comparator=next(r for r in records if r['seed']==20261202 and r['calibration_size']==20 and r['arm']=='age_sensors')
    summary=dict(eligible_test_units=len(ids),excluded_test_units=100-len(ids),test_units=100,source_member_hashes=hashes,
        models_evaluated=len(records),prediction_rows=len(predictions),new_fits=0,primary=primary,original_allocation_comparator=comparator,
        limits='Eligibility selects trajectories recorded at least 100 cycles; same test units reused for all models. No fleet-wide or aircraft coverage guarantee; after this run test data are no longer untouched.')
    (OUT/'summary.json').write_text(json.dumps(summary,indent=2,allow_nan=False))
    for name,digest in freeze['sha256'].items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
    print(json.dumps(summary,indent=2))


if __name__=='__main__':main()
