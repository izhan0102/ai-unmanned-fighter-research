"""Run from fresh directories outside checkout with site packages disabled."""
from pathlib import Path,PurePosixPath
import hashlib,json,subprocess,sys,tempfile,zipfile
ROOT=Path(__file__).resolve().parents[1]
def main():
    output=ROOT/'06_experiments/results/portable_score_replay_v0_1';assert not output.exists();output.mkdir(parents=True)
    build=json.loads((ROOT/'07_logs/part_68_portable_package_build.json').read_text(encoding='utf-8'));archive=ROOT/build['zip_path'];require_hash=hashlib.sha256(archive.read_bytes()).hexdigest();assert require_hash==build['zip_sha256']
    scratch=Path(tempfile.mkdtemp(prefix='ufa_score_replay_'));assert not scratch.resolve().is_relative_to(ROOT.parent.resolve())
    def extract(name):
        target=scratch/name;target.mkdir()
        with zipfile.ZipFile(archive) as z:
            assert all(not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts for n in z.namelist());z.extractall(target)
        return target
    clean=extract('clean');report=clean/'report.json';run=subprocess.run([sys.executable,'-I','-S',str(clean/'replay.py'),'--output',str(report)],cwd=clean,capture_output=True,text=True,encoding='utf-8',timeout=180)
    (output/'clean_stdout.txt').write_text(run.stdout,encoding='utf-8');(output/'clean_stderr.txt').write_text(run.stderr,encoding='utf-8');assert run.returncode==0,run.stderr
    result=json.loads(report.read_text(encoding='utf-8'));assert result['passed'] and result['new_model_fits']==0
    (output/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    changed=extract('tampered');target=changed/'inputs/result.json';assert target.resolve().is_relative_to(changed.resolve());target.write_bytes(target.read_bytes()+b'\n')
    bad=subprocess.run([sys.executable,'-I','-S',str(changed/'replay.py')],cwd=changed,capture_output=True,text=True,encoding='utf-8',timeout=30)
    assert bad.returncode!=0 and 'Checksum mismatch: inputs/result.json' in bad.stderr
    assert hashlib.sha256(archive.read_bytes()).hexdigest()==require_hash
    audit={'passed':True,'clean_exit_code':run.returncode,'tamper_exit_code':bad.returncode,'tamper_stderr':bad.stderr.strip(),'outside_checkout':True,'isolated_interpreter_flags':['-I','-S'],'third_party_packages_required':False,'local_feature_cache_required':False,'network_calls_in_replay_code':False,'os_network_sandbox_enforced':False,'scratch_directory':str(scratch),'original_zip_sha256_unchanged':require_hash,'scope':'Local isolated recalculation, not independent personnel or fresh model training.'}
    (ROOT/'07_logs/part_69_isolated_package_checks.json').write_text(json.dumps(audit,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'checks':audit,'primary':result['primary_U_minus_W'],'rounding_conclusion_stable':result['positive_mean_and_sign_reversing_deletion_at_all_declared_precisions'],'max_mean_rounding_change':result['max_absolute_mean_change_across_declared_precisions']},indent=2))
if __name__=='__main__':main()
