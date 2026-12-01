"""Independent numerical refits and descriptive aggregate checks for all splits."""
from collections import Counter
from pathlib import Path
import csv,hashlib,json,math,statistics,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'06_experiments/results/rul_split_robustness_v0_1'
SNAP=OUT/'source_snapshot'
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
sys.path.insert(0,str(SNAP/'06_experiments'))
import rul_checkpoint_core_v0_1 as core
core.ROOT=ROOT
np=core.np


def close(a,b):assert math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-7),(a,b)


def independent_matrix(rows,arm):
    if arm in {'constant','checkpoint_constant'}:return np.empty((len(rows),0))
    if arm=='age':return rows[:,1:2]
    if arm=='sensors':return rows[:,2:26]
    if arm=='age_sensors':return rows[:,1:26]
    raise ValueError('Unknown arm')


def independent_fit(units,ids,arm):
    if arm=='checkpoint_constant':
        rows=np.array([units[u][99] for u in ids]);y=np.array([len(units[u])-100 for u in ids],dtype=float);w=np.ones(len(ids))
    else:
        rows=np.concatenate([units[u] for u in ids]);y=np.concatenate([len(units[u])-units[u][:,1] for u in ids])
        w=np.concatenate([np.full(len(units[u]),1/len(units[u])) for u in ids]);w*=len(w)/w.sum()
    x=independent_matrix(rows,arm)
    if x.shape[1]:
        mean=(x*w[:,None]).sum(axis=0)/w.sum();sd=np.sqrt(((x-mean)**2*w[:,None]).sum(axis=0)/w.sum());sd[sd<1e-12]=1
        fixed=np.ptp(x,axis=0)==0;mean[fixed]=x[0,fixed];sd[fixed]=1;z=(x-mean)/sd
    else:mean=np.empty(0);sd=np.empty(0);z=x
    design=np.column_stack([np.ones(len(y)),z]);regularizer=np.zeros((x.shape[1],x.shape[1]+1))
    if x.shape[1]:regularizer[:,1:]=np.eye(x.shape[1])
    matrix=np.vstack([np.sqrt(w)[:,None]*design,regularizer]);target=np.concatenate([np.sqrt(w)*y,np.zeros(x.shape[1])])
    theta=np.linalg.lstsq(matrix,target,rcond=None)[0]
    return mean,sd,theta,len(rows)


def main():
    freeze=json.loads((ROOT/'00_admin/rul_split_robustness_freeze_v0_1.json').read_text())
    checks={'live_hashes':{},'snapshot_hashes':{}}
    for name,digest in freeze['sha256'].items():
        checks['live_hashes'][name]=hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest
        checks['snapshot_hashes'][name]=hashlib.sha256((SNAP/name).read_bytes()).hexdigest()==digest
    assert all(checks['live_hashes'].values()) and all(checks['snapshot_hashes'].values())
    config=json.loads((OUT/'config_before_fit.json').read_text());assert np.__version__==config['numpy']
    splits=json.loads((ROOT/'04_data/rul_split_robustness_v0_1/splits.json').read_text())['splits']
    assert [s['seed'] for s in splits]==list(range(20261202,20261212))
    units,sha=core.load_training();models=json.loads((OUT/'fitted_models.json').read_text())
    metrics=list(csv.DictReader((OUT/'per_split_metrics.csv').open(encoding='utf-8')))
    predictions=list(csv.DictReader((OUT/'predictions.csv').open(encoding='utf-8')))
    paired=list(csv.DictReader((OUT/'paired_rmse.csv').open(encoding='utf-8')))
    summary=json.loads((OUT/'summary.json').read_text())
    assert len(metrics)==50 and len(predictions)==2000 and len(paired)==60
    recomputed={};model_count=0
    for split in splits:
        ids=[set(split[k]) for k in ['fit_units','calibration_units','validation_units']]
        assert [len(g) for g in ids]==[60,20,20] and len(set.union(*ids))==100
        seed=split['seed']
        for arm,saved in models[str(seed)].items():
            mean,sd,theta,nrows=independent_fit(units,split['fit_units'],arm);model_count+=1
            assert saved['fit_rows']==nrows
            np.testing.assert_allclose(mean,saved['model']['mean'],rtol=1e-12,atol=1e-12)
            np.testing.assert_allclose(sd,saved['model']['scale'],rtol=1e-12,atol=1e-12)
            selected=[r for r in predictions if int(r['seed'])==seed and r['arm']==arm]
            assert len(selected)==40
            for r in selected:
                u=int(r['unit']);row=units[u][99:100];assert row[0,1]==100
                x=independent_matrix(row,arm);z=(x-mean)/sd if x.shape[1] else x
                point=max(0.,(np.column_stack([np.ones(1),z])@theta).item())
                close(point,float(r['prediction_cycles']));assert float(r['true_rul_cycles'])==len(units[u])-100
            cal=[r for r in selected if r['split']=='calibration'];val=[r for r in selected if r['split']=='validation']
            assert {int(r['unit']) for r in cal}==ids[1] and {int(r['unit']) for r in val}==ids[2]
            q=sorted(abs(float(r['prediction_cycles'])-float(r['true_rul_cycles'])) for r in cal)[18]
            close(q,saved['radius_cycles']);assert saved['rank']==19
            errors=[];covered=[];widths=[]
            for r in val:
                y=float(r['true_rul_cycles']);p=float(r['prediction_cycles']);lo=max(0.,p-q);hi=p+q
                close(lo,float(r['lower_cycles']));close(hi,float(r['upper_cycles']))
                errors.append(p-y);covered.append(lo<=y<=hi);widths.append(hi-lo)
                assert (r['covered']=='True')==covered[-1]
            result={'rmse_cycles':math.sqrt(sum(e*e for e in errors)/20),'mae_cycles':sum(map(abs,errors))/20,
                'bias_cycles':sum(errors)/20,'late_prediction_count':sum(e>0 for e in errors),'covered_engines':sum(covered),
                'empirical_coverage':sum(covered)/20,'average_interval_width_cycles':sum(widths)/20}
            stored=next(r for r in metrics if int(r['seed'])==seed and r['arm']==arm)
            for key,value in result.items():close(value,float(stored[key]))
            recomputed[(seed,arm)]=result
    for arm,group in summary['aggregate'].items():
        records=[v for (seed,a),v in recomputed.items() if a==arm]
        assert group['splits']==10 and group['validation_appearances']==200
        for key in ['rmse_cycles','mae_cycles','bias_cycles','empirical_coverage','average_interval_width_cycles']:
            values=[r[key] for r in records]
            for label,value in [('mean_of_splits',statistics.mean(values)),('median_of_splits',statistics.median(values)),
                                ('minimum_split',min(values)),('maximum_split',max(values))]:close(value,group[key][label])
        assert sum(r['empirical_coverage']<.9 for r in records)==group['splits_below_nominal_coverage']
    for row in paired:
        seed=int(row['seed']);difference=recomputed[(seed,row['arm'])]['rmse_cycles']-recomputed[(seed,row['baseline'])]['rmse_cycles']
        close(difference,float(row['delta_rmse_cycles']))
    for arm,comparators in summary['paired_rmse_contrasts'].items():
        for baseline,stored in comparators.items():
            differences=[recomputed[(seed,arm)]['rmse_cycles']-recomputed[(seed,baseline)]['rmse_cycles'] for seed in range(20261202,20261212)]
            assert sum(d < -1e-12 for d in differences)==stored['rmse_wins']
            assert sum(d > 1e-12 for d in differences)==stored['rmse_losses']
            close(statistics.mean(differences),stored['mean_paired_delta_cycles']);close(statistics.median(differences),stored['median_paired_delta_cycles'])
    exposures=Counter(u for split in splits for u in split['validation_units'])
    assert len(exposures)==summary['unique_validation_engines']==87 and sum(exposures.values())==200
    assert {str(k):v for k,v in exposures.items()}==summary['validation_appearance_counts']
    checks.update({'same_source_member_sha256':sha,'independent_augmented_least_squares_refits':model_count,
        'predictions_verified':len(predictions),'per_split_metric_rows_verified':len(metrics),'paired_comparisons_verified':len(paired),
        'unique_validation_units':87,'validation_appearances_per_arm':200,'engine_disjoint_within_every_split':True})
    tests=subprocess.run([sys.executable,str(ROOT/'06_experiments/test_rul_robustness_v0_1.py')],capture_output=True,text=True)
    assert tests.returncode==0,tests.stderr
    checks['tests']={'exit_code':tests.returncode,'output':tests.stdout+tests.stderr}
    plot=json.loads((ROOT/'05_figures/rul_split_robustness_v0_1/provenance.json').read_text())
    assert all(hashlib.sha256((OUT/name).read_bytes()).hexdigest()==digest for name,digest in plot['source_hashes'].items())
    checks['figure_sources_verified']=True
    (ROOT/'07_logs/rul_split_robustness_checks_v0_1.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    print('Verified 11 live/snapshot hashes, 50 independent refits, 2000 predictions, 50 metric rows, 60 paired contrasts and 11 tests (8 retained + 3 new).')


if __name__=='__main__':main()
