"""Preserve prior artifacts and record completed controlled result."""
from pathlib import Path
import hashlib,json
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    out=ROOT/'07_logs/parts_66_67_worklog.json';assert not out.exists();manifest=json.loads((ROOT/'07_logs/manifest.json').read_text(encoding='utf-8'));preserved=0
    for row in manifest['files']:
        p=ROOT/row['path']
        if p==ROOT/'README.md':continue
        assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256'],str(p)
        preserved+=1
    result=json.loads((ROOT/'06_experiments/results/alfa_class_mass_control_v0_1/result.json').read_text(encoding='utf-8'));checks=json.loads((ROOT/'07_logs/part_67_class_mass_control_checks.json').read_text(encoding='utf-8'));assert checks['passed']
    fig=ROOT/'05_figures/alfa_class_mass_control_v0_1/class_mass_control.png'
    (fig.parent/'visual_review.json').write_text(json.dumps({'reviewed':True,'method':'Rendered PNG inspected through view_image','findings':'All 12 groups and three arms visible; primary positive/negative effects, mean, near-zero median and sign-reversing influence warning legible; no clipping observed.','png_sha256':sha(fig)},indent=2)+'\n')
    report={'date':'2026-12-02','automated_assistance':'Codex assisted frozen diagnostic implementation, fixture checks, fixed statistical fits, independent score/gradient/metric reconstruction, figure inspection and evidence brief.','new_study_fits':36,'synthetic_fixture_fits_separate':5,'new_llm_training_or_downloads':0,'new_source_acquisition':False,'source_register_unchanged':True,'prior_artifacts_preserved_except_documented_index':preserved,'controlled_primary_mean_ap_difference':result['comparisons']['U_minus_W_ap']['mean'],'controlled_primary_median_ap_difference':result['comparisons']['U_minus_W_ap']['median'],'mean_after_largest_positive_group_removed':result['comparisons']['U_minus_W_ap']['leave_one_session_mean_range'][0],'class_mass_only_control_reproduced_inclusion_effect':False,'robust_favourable_recording_specific_effect_supported':False,'novel_method_or_priority_established':False,'external_validation':False,'fixed_model_branch_status':'Closed under the previously written stopping rule; no further family or parameter sweeps','deliverable':'03_notes/controlled_research_result_brief_v0_1.md','scope':'Offline public unarmed UAV dataset study; no operational flight or combat implementation.'}
    out.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
