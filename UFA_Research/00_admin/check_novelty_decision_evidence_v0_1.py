"""Verify referenced evidence and reconstruct class counts without fitting."""
from pathlib import Path
import csv,hashlib,json,math,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/annotation_replay_deps'))
import numpy as np
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    out=ROOT/'04_data/novelty_decision_v0_1';decision=json.loads((out/'decision.json').read_text(encoding='utf-8'))
    for path,h in decision['evidence_hashes'].items():assert sha(ROOT/path)==h
    with (out/'closest_work_matrix.csv').open(encoding='utf-8',newline='') as f:matrix=list(csv.DictReader(f))
    assert len(matrix)==9 and len({r['source_id'] for r in matrix})==9
    for row in matrix:assert sha(ROOT/row['local_source_path'])==row['source_sha256'] and row['reading_depth']
    manifest=json.loads((ROOT/'07_logs/part_62_primary_source_acquisition.json').read_text(encoding='utf-8'))
    for record in manifest['records']:assert 'path' in record and sha(ROOT/record['path'])==record['sha256']
    metadata=json.loads((ROOT/'04_data/alfa_paired_policy_features_v0_1/result.json').read_text(encoding='utf-8'));cache=ROOT.parent/metadata['local_cache_path'];assert sha(cache)==metadata['cache_sha256']
    a=np.load(cache,allow_pickle=False);y,s,u,k=[a[v] for v in ['y','session','unknown','boundary_keep']];known=(~u)&k
    calculation=ROOT/'06_experiments/results/alfa_class_mass_confound_v0_1'
    with (calculation/'per_session_calculations.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==12
    for row in rows:
        sid=metadata['session_keys'].index(row['heldout_session']);train=known&(s!=sid);n=int(train.sum());p=int(y[train].sum());z=n-p;m=int(u.sum())
        assert [n,p,z,m]==[int(row[v]) for v in ['quarantine_training_rows','source_positive_training_rows','source_zero_training_rows','added_unknown_assumed_zero_rows']]
        q=p/n;inc=p/(n+m);w=float(row['negative_weight_for_class_mass_control'])
        assert abs(q-float(row['quarantine_positive_fraction']))<1e-12 and abs(inc-float(row['include_positive_fraction']))<1e-12
        assert math.isclose(z*w+p,n+m,rel_tol=1e-12) and math.isclose(p/(z*w+p),inc,rel_tol=1e-12)
        assert abs(100*(inc-q)-float(row['positive_fraction_change_percentage_points']))<1e-12
    with (out/'contribution_claim_ledger.csv').open(encoding='utf-8',newline='') as f:claims=list(csv.DictReader(f))
    assert len(claims)==8 and not decision['novelty_established'] and decision['method_novelty_decision']=='NO_GO'
    report={'passed':True,'primary_comparison_rows_hash_checked':9,'new_primary_source_bodies_checked':5,'claim_records':8,'session_class_mass_rows_reconstructed_from_frozen_cache':12,'model_fits':0,'scope':'Numerical/reference integrity only; this does not independently validate the literature interpretation or certify novelty.'}
    (ROOT/'07_logs/part_65_decision_evidence_checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
