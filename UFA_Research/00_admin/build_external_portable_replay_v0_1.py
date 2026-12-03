"""Build a source-bound, standard-library external-result replay release."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[1]
PACKAGE=ROOT/'08_reproducibility/external_recording_replay_v0_1'
ZIP=PACKAGE.with_suffix('.zip')
DATA=ROOT/'04_data/external_portable_replay_v0_1'
RESULT='06_experiments/results/external_recording_experiment_v1_0/'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')

def main():
    assert not PACKAGE.exists() and not ZIP.exists() and not DATA.exists()
    PACKAGE.mkdir();DATA.mkdir()
    inputs={
      'replay.py':'00_admin/external_portable_replay_v0_1.py',
      'protocol.md':'00_admin/external_recording_experiment_protocol_v1_0.md',
      'replay_protocol.md':'00_admin/external_portable_replay_protocol_v0_1.md',
      'feature_records.json':'04_data/external_recording_execution_v1_0/feature_records.json',
      'cohort.json':'04_data/external_recording_design_v1_0/cohort_before_features.json',
      'admission.json':'04_data/external_recording_execution_v1_0/content_admission.json',
      'admission_before_fits.json':RESULT+'admission_before_fits.json',
      'predictions.json':RESULT+'predictions.json',
      'fold_metrics.json':RESULT+'fold_metrics.json',
      'deletions.json':RESULT+'group_deletion_views.json',
      'expected_result.json':RESULT+'result.json',
      'original_study_fixtures.json':RESULT+'fixtures_before_real_fits.json',
      'original_raw_dependent_check.json':'07_logs/part_87_external_execution_checks.json'}
    inputs.update({f'model_fold_{f}_{a}.json':RESULT+f'model_fold_{f}_{a}.json' for f in range(3) for a in ('Q','U','W')})
    copied=[]
    for destination,source in inputs.items():
        p=ROOT/source;shutil.copyfile(p,PACKAGE/destination)
        copied.append({'package_path':destination,'source_path':source,'bytes':p.stat().st_size,'sha256':sha(p),'transformation':'Byte-for-byte copy'})
    save(PACKAGE/'provenance.json',{'date':'2026-12-04','package_version':'0.1','study':'Offline public unarmed UAV recording-level annotation-policy comparison','dataset_revision':'774a336a1d1d06b248927a35c2ea1f6869e9e1a4','dataset_creators':['Aykut Kabaoglu','Sanem Sariel'],'dataset_url':'https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset','paper_url':'https://arxiv.org/abs/2602.13900v1','source_licence_declaration':'CC BY 4.0; https://creativecommons.org/licenses/by/4.0/','derived_feature_transformation':'Eight whole-recording sensor-norm summaries under the included frozen protocol; source labels retained, identity aliases merged and fixed admission rules applied. These are derived features, not raw ULogs.','source_files':copied,'new_fits':0,'automated_assistance':True,'independent_personnel_replication':False})
    (PACKAGE/'README.md').write_text('''# External UAV recording result replay

This package recalculates the completed recording-level result using Python 3.10 or later and only the standard library. It includes derived features, saved model parameters, labels, weights, memberships and scores. It needs no NumPy, raw telemetry, parser installation, network service or GPU. It does not fit or retrain a model.

## Run

Extract the ZIP into a fresh folder. From that folder run:

```console
python -I -S replay.py --output ../external_replay_report.json
```

On Windows, use `py -3.13 -I -S replay.py --output ../external_replay_report.json`. Omit `--output` to print the report only. An existing output file is never overwritten. Success exits zero and reports `passed: true`; failed integrity or arithmetic checks exit nonzero.

## Checks

The replay checks its manifest, four hand-derived tied-score metric fixtures, recorded admission decisions, 107 eight-column derived feature records, all nine saved parameter sets, held-out identities and calendar dates, training-only preprocessing, assigned labels, class weights, U/W class mass, weighted objectives and normal-equation gradients. It reconstructs saved predictions and independently recalculates nine fold metric sets, all macro contrasts, pooled secondary metrics and 49 declared deletion views. Three selected groups have no admitted labelled data and their deletions repeat the baseline. No view is an independent replication or confidence interval.

Q trains only on labelled records. U adds eligible unannotated training recordings as assumed Normal. W uses labelled training but matches U's negative class mass. Only the 64 labelled recordings provide evaluation truth. The result is a negative equal-fold AP(U)-AP(W) difference for this fixed cohort; its interpretation remains bounded by the protocol.

## Limits

Features are supplied, not re-extracted from raw ULogs. The package cannot independently confirm physical labels, sample-level sensor values, genuine flight independence, causal mechanisms, population uncertainty or the original fitting procedure. The copied raw-dependent check report documents a different earlier verification scope and is not rerun here. Original synthetic solver fixtures are included as historical records only. Arithmetic replay does not establish novelty or an integrated aircraft capability.

The manifest detects modification relative to the supplied reference; it is not a signature or proof of origin. Someone replacing both data and manifest can alter that reference. The separately tested numerical checks catch the specific modified-feature case documented in the research archive, not every coordinated modification.

## Sources and attribution

Source data are UAV-SEAD by Aykut Kabaoglu and Sanem Sariel: https://arxiv.org/abs/2602.13900v1 and https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset . Source revision and CC BY 4.0 declaration are recorded in provenance.json. The source licence is https://creativecommons.org/licenses/by/4.0/ . The source creators retain attribution. Derived features and scores reflect the project's transformations and statistical baselines, not a reproduction of a published neural detector. Original annotations do not certify exact physical fault boundaries. No original PDF or raw ULog is redistributed here. No new blanket licence for unrelated code or source materials is asserted.

provenance.json lists every byte-identical copied artifact and source hash. Automated assistance and the absence of independent personnel replication are recorded. The full repository retains raw-dependent verification and the source-reading history.
''',encoding='utf-8')
    files=[{'path':p.name,'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(PACKAGE.iterdir()) if p.is_file()]
    save(PACKAGE/'manifest.json',{'version':'0.1','files':files,'integrity_not_authenticity':True})
    with zipfile.ZipFile(ZIP,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for p in sorted(PACKAGE.iterdir()):
            info=zipfile.ZipInfo(PACKAGE.name+'/'+p.name,date_time=(2026,12,4,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16
            archive.writestr(info,p.read_bytes())
    record={'date':'2026-12-04','recorded_utc':datetime.now(timezone.utc).isoformat(),'builder_sha256':sha(Path(__file__)),'package_path':str(PACKAGE.relative_to(ROOT)).replace('\\','/'),'zip_path':str(ZIP.relative_to(ROOT)).replace('\\','/'),'zip_sha256':sha(ZIP),'zip_bytes':ZIP.stat().st_size,'manifest_files':len(files),'copied_source_artifacts':len(copied),'raw_ULog_files':0,'new_model_fits':0,'validation_status':'PENDING_ISOLATED_CHECK'}
    save(DATA/'build_record.json',record);print(json.dumps(record,indent=2))

if __name__=='__main__':main()
