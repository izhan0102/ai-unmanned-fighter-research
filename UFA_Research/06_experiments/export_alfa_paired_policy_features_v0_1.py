"""Frozen local feature cache for a passive paired civil-UAV data-policy audit."""
from pathlib import Path
import ast
import csv
import gzip
import hashlib
import json
import zipfile
import alfa_annotation_replay_v0_1 as source
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / '04_data/alfa_paired_policy_features_v0_1'
CACHE = ROOT.parent / '.local_runtime/alfa_paired_policy_v0_1'

def sha(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        while block := stream.read(1_048_576):
            h.update(block)
    return h.hexdigest()

def rows(path):
    with path.open(encoding='utf-8', newline='') as stream:
        return list(csv.DictReader(stream))

def main():
    assert not OUT.exists() and not CACHE.exists()
    assert np.__version__ == '2.2.6' and pd.__version__ == '2.3.3'
    gate_path = ROOT / '04_data/alfa_annotation_value_gate_v0_1/result.json'
    gate = json.loads(gate_path.read_text()); assert gate['passed']
    protocol = ROOT / '00_admin/alfa_paired_ridge_policy_protocol_v0_1.md'
    acquisition_path = ROOT / '04_data/alfa_population_annotation_v0_1/acquisition.json'
    acquisition = json.loads(acquisition_path.read_text(encoding='utf-8')); assert acquisition['success']
    for member in acquisition['members']:
        assert sha(ROOT.parent / member['local_path']) == member['sha256']
    code_path = ROOT / '01_sources/artifact_metadata/S35_federated_code.zip'
    with zipfile.ZipFile(code_path) as z:
        code = z.read('src/prepare_data.py').decode('utf-8')
    functions, _ = source.load_reviewed_functions(code)
    features = [col for mapping in functions['TOPICS'].values() for col in mapping.values()]+[r[0] for r in functions['RESIDUALS']]
    assert len(features) == len(set(features)) == 52
    assert not set(features) & {'label','t_rel','onset_s','flight','client','condition'}
    assert not set(features) & {col for mapping in functions['LEAKY_TOPICS'].values() for col in mapping.values()}
    manifest_path = ROOT / '06_experiments/results/alfa_population_annotation_v0_1/population_manifest.csv'
    manifest = rows(manifest_path)
    bounds_path = ROOT / '04_data/alfa_annotation_value_gate_v0_1/folder_annotation_bounds.csv'
    bounds = {r['flight']: r for r in rows(bounds_path)}
    sessions = sorted({r['client'] for r in manifest}); session_ids = {s:i for i,s in enumerate(sessions)}
    OUT.mkdir(); CACHE.mkdir(parents=True)
    before = {'date':'2026-12-02','protocol_sha256':sha(protocol),'label_gate_sha256':sha(gate_path),
              'source_acquisition_sha256':sha(acquisition_path),'author_archive_sha256':sha(code_path),
              'previous_manifest_sha256':sha(manifest_path),'annotation_bounds_sha256':sha(bounds_path),
              'driver_sha256':sha(Path(__file__)),'source_helper_sha256':sha(Path(source.__file__)),
              'features':features,'timing_band_half_width_ns':200_000_000,'packages':{'numpy':np.__version__,'pandas':pd.__version__},
              'predictive_outcomes_seen':False}
    (OUT / 'config_before_export.json').write_text(json.dumps(before,indent=2)+'\n',encoding='utf-8')
    arrays = {k:[] for k in ['x','y','time','flight','session','unknown','boundary_keep']}; cases=[]
    for index, entry in enumerate(manifest):
        folder = ROOT.parent / '.local_runtime/alfa_population_annotation_v0_1/csv' / Path(entry['source_folder'])
        frame = functions['build_flight'](str(folder), entry['flight'], 10); assert frame is not None
        assert set(features) <= set(frame.columns)
        x = frame[features].to_numpy(dtype=np.float64); y = frame['label'].to_numpy(dtype=np.int8)
        t = np.array([stamp.value for stamp in frame.index], dtype=np.int64)
        assert len(x)==int(entry['rows']) and int((y==0).sum())==int(entry['zero_labels']) and np.isin(y,[0,1]).all()
        unknown = entry['explicit_unknown']=='True'; text = bounds[entry['flight']]['earliest_annotation_ns']
        onset = int(text) if text else None
        keep = np.ones(len(x),dtype=bool) if onset is None else np.abs(t-onset)>200_000_000
        arrays['x'].append(x); arrays['y'].append(y); arrays['time'].append(t)
        arrays['flight'].append(np.full(len(x),index,dtype=np.int16)); arrays['session'].append(np.full(len(x),session_ids[entry['client']],dtype=np.int16))
        arrays['unknown'].append(np.full(len(x),unknown,dtype=bool)); arrays['boundary_keep'].append(keep)
        cases.append({'flight_index':index,'flight':entry['flight'],'session_index':session_ids[entry['client']],'session':entry['client'],
                      'raw_name_candidate':entry['raw_name_candidate'],'unknown':unknown,'rows':len(x),
                      'timing_band_excluded_rows':int((~keep).sum()),'retained_rows':int(keep.sum()),
                      'retained_positive_labels':int(((y==1)&keep).sum()),'nonfinite_feature_cells':int((~np.isfinite(x)).sum())})
    packed = {k:np.concatenate(v,axis=0) for k,v in arrays.items()}
    assert len(packed['y'])==49165 and int(packed['unknown'].sum())==2054
    # Verify all labels and grid times against the earlier independently checked output.
    prior = ROOT / '06_experiments/results/alfa_population_annotation_v0_1/all_grid_labels.csv.gz'
    with gzip.open(prior,'rt',encoding='utf-8',newline='') as stream:
        for n,row in enumerate(csv.DictReader(stream)):
            assert int(row['timestamp_ns'])==packed['time'][n] and int(row['artifact_label'])==packed['y'][n]
            assert row['flight']==cases[int(packed['flight'][n])]['flight']
    assert n+1==len(packed['y'])
    local = CACHE / 'features.npz'; np.savez_compressed(local,**packed)
    with (OUT/'case_membership.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=list(cases[0]));writer.writeheader();writer.writerows(cases)
    result={'date':'2026-12-02','local_cache_path':str(local.relative_to(ROOT.parent)),'cache_sha256':sha(local),
            'cache_bytes':local.stat().st_size,'features':features,'session_keys':sessions,'cases':cases,
            'total_rows':len(packed['y']),'known_evaluation_rows_after_band':int(((~packed['unknown'])&packed['boundary_keep']).sum()),
            'excluded_known_timing_rows':int(((~packed['unknown'])&(~packed['boundary_keep'])).sum()),
            'unknown_rows_training_sensitivity_only':int(packed['unknown'].sum()),'new_model_fits':0,
            'scope':'Offline source-derived features; no ranking outcomes yet; raw features kept only in ignored local cache.'}
    (OUT/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:v for k,v in result.items() if k not in {'cases','features','session_keys'}},indent=2))

if __name__=='__main__':
    main()
