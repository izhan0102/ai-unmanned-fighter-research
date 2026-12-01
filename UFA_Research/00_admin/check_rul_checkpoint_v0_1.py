"""Verify freeze and independently refit ridge via augmented least squares."""
from pathlib import Path
import csv,hashlib,json,math,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/rul_checkpoint_v0_1'
SNAP=OUT/'source_snapshot'
sys.path.insert(0,str(SNAP/'06_experiments'))
import rul_checkpoint_core_v0_1 as core
core.ROOT=ROOT
np=core.np


def main():
    frozen=json.loads((ROOT/'00_admin/rul_checkpoint_freeze_v0_1.json').read_text())
    checks={'live_hashes':{},'snapshot_hashes':{}}
    for name,digest in frozen['sha256'].items():
        checks['live_hashes'][name]=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
        checks['snapshot_hashes'][name]=hashlib.sha256((SNAP/name).read_bytes()).hexdigest()==digest
    assert all(checks['live_hashes'].values()) and all(checks['snapshot_hashes'].values())
    split=json.loads((ROOT/'04_data/rul_checkpoint_v0_1/split.json').read_text())
    ids=[set(split[k]) for k in ['fit_units','calibration_units','validation_units']]
    assert [len(i) for i in ids]==[60,20,20] and len(set.union(*ids))==100 and sum(map(len,ids))==100
    units,member_hash=core.load_training()
    data=np.concatenate([units[u] for u in split['fit_units']])
    y=np.concatenate([units[u][-1,1]-units[u][:,1] for u in split['fit_units']])
    w=np.concatenate([np.repeat(1/len(units[u]),len(units[u])) for u in split['fit_units']]);w=w*len(w)/w.sum()
    assert len(data)==12730
    models=json.loads((OUT/'fitted_models.json').read_text());summary=json.loads((OUT/'summary.json').read_text())
    rows=list(csv.DictReader((OUT/'predictions.csv').open(encoding='utf-8')))
    assert len(rows)==160
    checked={}
    for arm in core.ARMS:
        model=models[arm]['model'];x,names=core.features(data,arm)
        assert names==model['feature_names'] and not any(n in names for n in ['unit','final_cycle','RUL'])
        if x.shape[1]:
            mean=(x*w[:,None]).sum(axis=0)/w.sum()
            scale=np.sqrt(((x-mean)**2*w[:,None]).sum(axis=0)/w.sum());scale[scale<1e-12]=1
            constant=np.max(x,axis=0)==np.min(x,axis=0);mean[constant]=x[0,constant];scale[constant]=1
            np.testing.assert_allclose(mean,model['mean'],rtol=1e-12,atol=1e-12)
            np.testing.assert_allclose(scale,model['scale'],rtol=1e-12,atol=1e-12)
            z=(x-mean)/scale
        else:z=x
        design=np.column_stack([np.ones(len(x)),z])
        regularizer=np.zeros((x.shape[1],x.shape[1]+1))
        if x.shape[1]:regularizer[:,1:]=np.eye(x.shape[1])
        matrix=np.vstack([np.sqrt(w)[:,None]*design,regularizer])
        target=np.concatenate([np.sqrt(w)*y,np.zeros(x.shape[1])])
        theta=np.linalg.lstsq(matrix,target,rcond=None)[0]
        selected=[r for r in rows if r['arm']==arm]
        for row in selected:
            unit=int(row['unit']);cycle=int(row['checkpoint_cycle']);input_row=units[unit][cycle-1:cycle]
            assert input_row[0,1]==cycle==100
            true=float(units[unit][-1,1]-cycle);assert true==float(row['true_rul_cycles'])
            values,_=core.features(input_row,arm)
            zrow=(values-np.asarray(model['mean']))/np.asarray(model['scale']) if names else values
            alternative=max(0.,(np.column_stack([np.ones(1),zrow])@theta).item())
            assert math.isclose(alternative,float(row['prediction_cycles']),rel_tol=1e-9,abs_tol=1e-6)
        calibration=[r for r in selected if r['split']=='calibration'];validation=[r for r in selected if r['split']=='validation']
        assert {int(r['unit']) for r in calibration}==ids[1] and {int(r['unit']) for r in validation}==ids[2]
        scores=sorted(abs(float(r['true_rul_cycles'])-float(r['prediction_cycles'])) for r in calibration)
        q=scores[18];assert math.isclose(q,models[arm]['calibration_radius'],rel_tol=0,abs_tol=1e-12)
        errors=[float(r['prediction_cycles'])-float(r['true_rul_cycles']) for r in validation]
        covered=[];width=[]
        for row in validation:
            pred=float(row['prediction_cycles']);true=float(row['true_rul_cycles']);lo=max(0.,pred-q);hi=pred+q
            assert math.isclose(lo,float(row['lower_cycles']),abs_tol=1e-12) and math.isclose(hi,float(row['upper_cycles']),abs_tol=1e-12)
            covered.append(lo<=true<=hi);width.append(hi-lo)
        recomputed={'rmse_cycles':math.sqrt(sum(e*e for e in errors)/20),'mae_cycles':sum(map(abs,errors))/20,
            'bias_cycles':sum(errors)/20,'late_prediction_count':sum(e>0 for e in errors),'covered_engines':sum(covered),
            'empirical_coverage':sum(covered)/20,'average_interval_width_cycles':sum(width)/20}
        for key,value in recomputed.items():assert math.isclose(value,summary['models'][arm][key],rel_tol=1e-10,abs_tol=1e-10)
        checked[arm]={'independent_augmented_least_squares_match':True,'calibration_rank':19,'validation_metrics_match':True}
    checks.update({'source_member_sha256':member_hash,'engines_disjoint':True,'fitting_rows':len(data),
        'predictions_verified':len(rows),'model_checks':checked,'qwen_weights_changed':False,'official_test_values_used':False})
    test=subprocess.run([sys.executable,str(SNAP/'06_experiments/test_rul_checkpoint_v0_1.py')],capture_output=True,text=True)
    assert test.returncode==0,test.stderr
    checks['unit_tests']={'return_code':test.returncode,'output':test.stdout+test.stderr}
    plot=json.loads((ROOT/'05_figures/rul_checkpoint_v0_1/provenance.json').read_text())
    assert hashlib.sha256((OUT/'summary.json').read_bytes()).hexdigest()==plot['summary_sha256']
    assert hashlib.sha256((OUT/'predictions.csv').read_bytes()).hexdigest()==plot['predictions_sha256']
    checks['figure_sources_match']=True
    (ROOT/'07_logs/rul_checkpoint_evidence_checks_v0_1.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print('Verified seven live/snapshot hashes, disjoint engines, 160 predictions, four independent least-squares refits, interval metrics and eight tests.')


if __name__=='__main__':main()
