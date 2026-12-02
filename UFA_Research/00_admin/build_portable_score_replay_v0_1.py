"""Build a bounded, standalone derived-score package with original input hashes."""
from pathlib import Path
import hashlib,json,shutil,zipfile
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'08_reproducibility/uav_policy_score_replay_v0_1'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    assert not OUT.exists();(OUT/'inputs').mkdir(parents=True);origin=[]
    source=ROOT/'06_experiments/results/alfa_class_mass_control_v0_1'
    for name in ['predictions.csv.gz','result.json','session_metrics.csv','paired_effects.csv','fit_log.json','fit_membership.csv']:
        p=source/name;target=OUT/'inputs'/name;shutil.copyfile(p,target);origin.append({'package_path':str(target.relative_to(OUT)).replace('\\','/'),'original_path':str(p.relative_to(ROOT)),'sha256':digest(p)})
    p=ROOT/'04_data/alfa_paired_policy_features_v0_1/result.json';shutil.copyfile(p,OUT/'inputs/feature_export_metadata.json');origin.append({'package_path':'inputs/feature_export_metadata.json','original_path':str(p.relative_to(ROOT)),'sha256':digest(p)})
    shutil.copyfile(ROOT/'00_admin/portable_score_replay_v0_1.py',OUT/'replay.py')
    (OUT/'README.md').write_text('''# Standalone UAV policy score replay v0.1

I provide this package to make the saved-score result independently recalculable. It uses only Python 3.10+ standard-library modules. It needs no NumPy, GPU, network service, model weights, training data or local research cache.

## Run

Extract the ZIP to a new directory and run:

```console
python -I -S replay.py --output report.json
```

On Windows, `py -3.13 -I -S replay.py --output report.json` selects the interpreter used for the archived test. Use a new output filename for a repeated run. Omitting `--output` prints the report without writing it. A successful run exits with code zero and reports `passed: true`. A checksum or metric failure exits nonzero.

## What is checked

The package verifies its listed file hashes; passes six hand-derived tie/rank fixtures; recomputes 36 session metric rows, three pooled metric sets, three paired contrasts and influence summaries; and checks included membership/class-mass bookkeeping. It preserves original predictions. It also reports all predefined score-rounding levels: full precision and 12, 10, 8, 6 and 4 decimal places. These are exploratory numerical sensitivity checks, not new trained models or replacement results.

Q quarantines the explicitly unlabelled source recording. U includes it under an assumed-zero label. W matches U's class mass without adding its features. All three original arms used the same preprocessing fitted on Q training. The same 46,967 labelled evaluation rows are used throughout. AP is average precision, not accuracy.

## Limits

This is saved-score reanalysis, not a fresh training reproduction. Raw features, fitted model files and local data archives are intentionally absent. Correct hashes and metrics cannot prove that training was correct, labels reflect physical truth, grouping keys certify separate flights, or a result generalises. The larger repository retains model parameters and a separate raw-feature-dependent training verification script.

The manifest is an integrity reference, not a cryptographic signature. Someone replacing both a file and its manifest can bypass that integrity reference. No security/authenticity claim is made.

The original study is same-corpus development. Mean gains, per-group harms, near-zero median and the sign-reversing group-deletion result must be interpreted together. Packaging is not a new algorithm, independent external validation or proof of novelty.

## Sources and attribution

Original ALFA dataset: Keipour, Mousaei and Scherer, ALFA: A Dataset for UAV Fault and Anomaly Detection, IJRR 2021, https://doi.org/10.1177/0278364920966642 ; creator page https://theairlab.org/alfa-dataset/ . Original dataset authors retain their rights and attribution. The registry declares CC BY 4.0 while the bundled README has a different licence declaration; the research archive records that unresolved source discrepancy. This package does not relicense original telemetry.

Reviewed preprocessing artifact: https://doi.org/10.5281/zenodo.22995000 . The study's scores come from the repository's own fixed statistical baselines, not a reproduced published neural-model result. `provenance.json` lists original paths and hashes for every copied input. No telemetry values or combat/flight-control implementation are included.
''',encoding='utf-8')
    (OUT/'provenance.json').write_text(json.dumps({'date':'2026-12-02','inputs':origin,'protocol_sha256':digest(ROOT/'00_admin/portable_replay_protocol_v0_1.md'),'scope':'Derived scores and source metadata; no raw features or model fitting.','assistance':'Codex assisted artifact construction and verification; original sources retain attribution.'},indent=2)+'\n',encoding='utf-8')
    files=[{'path':str(p.relative_to(OUT)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':digest(p)} for p in sorted(OUT.rglob('*')) if p.is_file()]
    (OUT/'manifest.json').write_text(json.dumps({'files':files,'self_hash_excluded':True},indent=2)+'\n',encoding='utf-8')
    target=OUT.with_suffix('.zip');assert not target.exists()
    with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as archive:
        for p in sorted(OUT.rglob('*')):
            if p.is_file():
                # Fixed ZIP metadata enables byte-reproducible packaging, not a claimed creation time.
                info=zipfile.ZipInfo(str(p.relative_to(OUT)).replace('\\','/'),date_time=(2026,12,2,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o100644<<16;archive.writestr(info,p.read_bytes(),compresslevel=9)
    result={'package_directory':str(OUT.relative_to(ROOT)),'zip_path':str(target.relative_to(ROOT)),'zip_bytes':target.stat().st_size,'zip_sha256':digest(target),'manifest_input_files':len(files),'source_inputs':len(origin),'fixed_zip_timestamps':'2026-12-02 00:00:00 as deterministic format metadata, not file creation evidence','model_fits':0}
    (ROOT/'07_logs/part_68_portable_package_build.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
