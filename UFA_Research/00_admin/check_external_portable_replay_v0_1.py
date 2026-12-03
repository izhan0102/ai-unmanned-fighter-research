"""Validate the portable ZIP in isolated processes outside the checkout; no fits."""
from pathlib import Path
import ast,hashlib,json,os,shutil,subprocess,sys,tempfile,zipfile
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'04_data/external_portable_replay_v0_1'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2,allow_nan=False)+'\n',encoding='utf-8')

def main():
    assert not (OUT/'validation.json').exists()
    build=read(OUT/'build_record.json');archive=ROOT/build['zip_path'];assert sha(archive)==build['zip_sha256']
    scratch=Path(tempfile.mkdtemp(prefix='ufa_external_replay_')).resolve()
    assert not scratch.is_relative_to(ROOT.parent.resolve())
    with zipfile.ZipFile(archive) as zipped:
        assert zipped.testzip() is None and sum(i.file_size for i in zipped.infolist())<4*1024*1024
        for item in zipped.infolist():
            assert (scratch/item.filename).resolve().is_relative_to(scratch)
            assert not item.filename.endswith('.ulg') and ((item.external_attr>>16)&0o170000)!=0o120000
        zipped.extractall(scratch)
    base=scratch/'external_recording_replay_v0_1';script=base/'replay.py'
    tree=ast.parse(script.read_text(encoding='utf-8'))
    imports={a.name.split('.')[0] for n in ast.walk(tree) if isinstance(n,ast.Import) for a in n.names}|{n.module.split('.')[0] for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.module}
    assert imports<=sys.stdlib_module_names and not imports&{'numpy','pyulog','pandas','sklearn'}
    def run(folder,output=None):
        cmd=[sys.executable,'-I','-S',str(folder/'replay.py')]
        if output is not None:cmd+=['--output',str(output)]
        result=subprocess.run(cmd,cwd=scratch,env={**os.environ,'PYTHONPATH':str(scratch/'nonexistent_path'),'PYTHONNOUSERSITE':'1'},capture_output=True,text=True,encoding='utf-8',timeout=45)
        return {'exit_code':result.returncode,'stdout':result.stdout,'stderr':result.stderr,'isolated_flags':['-I','-S']}
    output=scratch/'successful_report.json';clean=run(base,output)
    assert clean['exit_code']==0,clean
    report=read(output);assert report['passed'] and report['model_fits']==0 and report['raw_logs_read']==0
    assert report['parameter_sets_verified']==9 and report['fold_metric_sets_verified']==9 and report['deletion_views_verified']==49
    assert report['nonempty_deletions']==46 and report['empty_selected_deletions']==3
    assert abs(report['primary_AP_U_minus_W']+0.05147223147223142)<1e-12
    old_output=sha(output);overwrite=run(base,output)
    assert overwrite['exit_code']!=0 and sha(output)==old_output and not json.loads(overwrite['stdout'])['passed']
    first=scratch/'modified_score';shutil.copytree(base,first)
    scores=read(first/'predictions.json');old_score=scores[0]['score'];scores[0]['score']+=.1;save(first/'predictions.json',scores)
    changed_score=run(first);assert changed_score['exit_code']!=0 and 'Integrity mismatch: predictions.json' in changed_score['stdout']
    second=scratch/'modified_feature_rehashed';shutil.copytree(base,second)
    features=read(second/'feature_records.json');old_feature=features['records'][0]['features'][0];features['records'][0]['features'][0]+=1.;save(second/'feature_records.json',features)
    manifest=read(second/'manifest.json');entry=next(r for r in manifest['files'] if r['path']=='feature_records.json');entry['bytes']=(second/'feature_records.json').stat().st_size;entry['sha256']=sha(second/'feature_records.json');save(second/'manifest.json',manifest)
    changed_feature=run(second);assert changed_feature['exit_code']!=0 and 'Integrity mismatch' not in changed_feature['stdout']
    assert any(v in changed_feature['stdout'] for v in ['Training-only median','Training-only mean','Training-only scale','Saved parameters violate normal equations','Saved-parameter prediction']),changed_feature
    assert sha(archive)==build['zip_sha256']
    published=ROOT/build['package_path']
    for row in read(published/'manifest.json')['files']:assert sha(published/row['path'])==row['sha256']
    validation={'date':'2026-12-04','all_passed':True,'scratch_outside_checkout':str(scratch),'scratch_retained_locally':True,'archive_sha256':sha(archive),'archive_bytes':archive.stat().st_size,'stdlib_import_roots':sorted(imports),'isolated_clean_run':clean,'clean_report':report,'overwrite_rejected_and_original_preserved':overwrite,'score_tamper':{'identity':scores[0]['identity'],'original':old_score,'modified':scores[0]['score'],'manifest_changed':False,'run':changed_score},'rehashed_feature_tamper':{'identity':features['records'][0]['identity'],'feature_index':0,'original':old_feature,'modified':features['records'][0]['features'][0],'only_feature_manifest_entry_updated':True,'run':changed_feature},'published_package_unchanged':True,'new_model_fits':0,'scope':'Isolated derived-input arithmetic replay and two specified modification tests, not raw-data re-extraction, new fitting, independent personnel replication or general tamper resistance.'}
    save(OUT/'validation.json',validation)
    summary={k:validation[k] for k in ['date','all_passed','archive_sha256','archive_bytes','stdlib_import_roots','published_package_unchanged','new_model_fits','scope']};summary['parameter_sets_verified']=report['parameter_sets_verified'];summary['primary_AP_difference_pp']=report['AP_difference_percentage_points'];summary['modified_score_rejected']=True;summary['rehashed_modified_feature_rejected']=True;summary['overwrite_rejected']=True
    save(ROOT/'07_logs/part_90_portable_replay_checks.json',summary);print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
