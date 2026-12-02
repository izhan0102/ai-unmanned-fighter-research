"""Record portable artifact and rounding sensitivity without novelty inflation."""
from pathlib import Path
import hashlib,json,csv
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    output=ROOT/'07_logs/parts_68_69_worklog.json';assert not output.exists()
    old=json.loads((ROOT/'07_logs/manifest.json').read_text(encoding='utf-8'));preserved=0
    for row in old['files']:
        p=ROOT/row['path']
        if p==ROOT/'README.md':continue
        assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],str(p)
        preserved+=1
    result=json.loads((ROOT/'06_experiments/results/portable_score_replay_v0_1/result.json').read_text(encoding='utf-8'));check=json.loads((ROOT/'07_logs/part_69_isolated_package_checks.json').read_text(encoding='utf-8'));assert result['passed'] and check['passed']
    target=ROOT/'06_experiments/results/portable_score_replay_v0_1/precision_summary.csv'
    with target.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(['decimal_places','mean_delta_ap_percentage_points','median_delta_ap_percentage_points','positive','negative','tied','lowest_leave_one_mean_percentage_points','highest_leave_one_mean_percentage_points'])
        for r in result['precision_sensitivity']:w.writerow([r['decimal_places'],100*r['mean'],100*r['median'],r['positive'],r['negative'],r['tied'],*[100*v for v in r['leave_one_session_mean_range']]])
    report={'date':'2026-12-02','automated_assistance':'Codex assisted standalone artifact development, hand-derived ranking fixtures, isolated local replay, integrity-failure check and numerical sensitivity reporting.','new_model_fits':0,'new_model_or_package_downloads':0,'new_source_acquisition':False,'prior_artifacts_preserved_except_documented_index':preserved,'standalone_zip':'08_reproducibility/uav_policy_score_replay_v0_1.zip','standalone_zip_sha256':sha(ROOT/'08_reproducibility/uav_policy_score_replay_v0_1.zip'),'runs_outside_checkout_with_site_packages_disabled':True,'feature_cache_required':False,'tampered_reference_rejected':True,'precision_levels':['full',12,10,8,6,4],'qualitative_mean_and_deletion_conclusion_stable':result['positive_mean_and_sign_reversing_deletion_at_all_declared_precisions'],'max_mean_change_ap_percentage_points':100*result['max_absolute_mean_change_across_declared_precisions'],'novelty_goal_achieved':False,'external_validation':False,'scope':'Useful saved-score reproducibility artifact; not a new scientific contribution or aircraft-development solution.'}
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
