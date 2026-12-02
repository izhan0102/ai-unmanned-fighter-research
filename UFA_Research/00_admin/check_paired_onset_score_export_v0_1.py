"""Independently reconstruct newly exported scores from unchanged cached features."""
from pathlib import Path
import csv,gzip,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent/'.local_runtime/annotation_replay_deps'))
import numpy as np
def main():
    out=ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1';cfg=json.loads((out/'config_before_predictions.json').read_text(encoding='utf-8'));meta=json.loads((ROOT/'04_data/alfa_paired_policy_features_v0_1/result.json').read_text(encoding='utf-8'));cache=ROOT.parent/meta['local_cache_path'];assert hashlib.sha256(cache.read_bytes()).hexdigest()==cfg['cache_sha256']
    a=np.load(cache,allow_pickle=False);x,y,t,f,s,u,k=[a[v] for v in ['x','y','time','flight','session','unknown','boundary_keep']];ix=np.flatnonzero(~u)
    with gzip.open(out/'score_inputs.csv.gz','rt',encoding='utf-8',newline='') as stream:rows=list(csv.DictReader(stream))
    assert len(rows)==len(ix)==47111
    for i,r in zip(ix,rows,strict=True):assert int(r['cache_index'])==i and r['flight']==meta['cases'][int(f[i])]['flight'] and r['session']==meta['session_keys'][int(s[i])] and int(r['timestamp_ns'])==int(t[i]) and int(r['source_label'])==int(y[i]) and (r['ambiguous_boundary']=='True')==not_bool(k[i])
    mapping={int(r['cache_index']):r for r in rows};maximum=0.;models=0
    fits=json.loads((ROOT/'06_experiments/results/alfa_class_mass_control_v0_1/fit_log.json').read_text(encoding='utf-8'))
    for entry in fits:
        if entry['arm'] not in {'U','W'}:continue
        sid=meta['session_keys'].index(entry['heldout_session']);mask=(~u)&(s==sid);test=np.flatnonzero(mask);m=np.load(ROOT/entry['model_path'],allow_pickle=False)
        values=((np.where(np.isfinite(x[mask]),x[mask],m['medians'])-m['means'])/m['scales'])@m['beta']+float(m['intercept']);saved=np.array([float(mapping[int(i)][entry['arm']+'_score']) for i in test]);difference=float(abs(values-saved).max());assert np.allclose(values,saved,rtol=1e-9,atol=1e-9);maximum=max(maximum,difference);models+=1
    report={'passed':True,'frozen_models_reconstructed_without_refitting':models,'rows_matched_to_original_feature_export':len(rows),'previously_excluded_boundary_rows_checked':int(((~u)&~k).sum()),'max_prediction_difference':maximum,'unknown_recording_excluded':True,'new_model_fits':0}
    (ROOT/'07_logs/part_72_score_export_checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
def not_bool(value):return not bool(value)
if __name__=='__main__':main()
