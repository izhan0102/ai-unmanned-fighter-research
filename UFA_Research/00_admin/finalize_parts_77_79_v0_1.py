"""Record this AP development batch and preserve prior artifact integrity."""
from pathlib import Path
import csv,hashlib,io,json
ROOT=Path(__file__).resolve().parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    manifest=json.loads((ROOT/'07_logs/manifest.json').read_text(encoding='utf-8'))
    exceptions={'README.md','04_data\\source_register.csv','04_data/source_register.csv'}
    checked=0
    for r in manifest['files']:
        if r['path'] in exceptions:continue
        p=ROOT/r['path'];assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],r['path'];checked+=1
    register=ROOT/'04_data/source_register.csv';before=register.read_bytes();buf=io.StringIO(newline='');writer=csv.writer(buf)
    writer.writerow(['P51','Inferred Average Precision and TRECVID 2006','Primary NIST evaluation page; targeted full page review','https://www-nlpir.nist.gov/projects/tv2006/infAP.html','2026-12-02','Part 79: sampled-judgment AP estimation predates this work; no equivalence or priority claim'])
    writer.writerow(['P52','Estimating average precision with incomplete and imperfect judgments - Yilmaz and Aslam 2006','Primary ACM publisher metadata; full method not reviewed','https://doi.org/10.1145/1183614.1183633','2026-12-02','CIKM 2006 pages 102-111; metadata and related NIST page reviewed; not a full-paper method comparison'])
    assert b'P51,' not in before and b'P52,' not in before
    register.write_bytes(before+buf.getvalue().encode('utf-8'));assert register.read_bytes()[:len(before)]==before
    for path,prefix in [(ROOT.parent/'README.md','UFA_Research/'),(ROOT/'README.md','')]:
        text=path.read_text(encoding='utf-8');head,rest=text.split('\n',1)
        update=f'\nLatest verified extension: [paired AP onset bounds]({prefix}03_notes/part_78_paired_ap_results.md) use the same frozen scores and no new model fits. Across the declared label contract, macro AP difference is +1.489 to +1.576 percentage points. Removing the dominant session makes the entire range negative (-0.677 to -0.628 points), so boundary timing within this contract does not explain away the reversal. Full real enumeration and exact endpoint checks pass. [Part 79]({prefix}03_notes/part_79_ap_prior_art_and_decision.md) retains this as a bounded sensitivity result; methodological novelty and external validation remain unestablished.\n'
        path.write_text(head+'\n'+update+rest,encoding='utf-8')
    log={'date':'2026-12-02','parts':[77,78,79],'previous_commit':'baacee7a9261638c57d66824b5a09afe70415590','scope':'Offline public unarmed UAV fixed-score evaluation; no aircraft development or combat capability.','new_model_fits':0,'automated_assistance':True,'independent_human_replication':False,'prior_artifacts_verified_unchanged_excluding_readme_and_source_register':checked,'source_register_prefix':{'bytes':len(before),'sha256':hashlib.sha256(before).hexdigest(),'preserved':True},'checks':{'fixtures':'07_logs/part_77_ap_fixture_checks.json','real':'07_logs/part_78_ap_real_checks.json'},'visual_review':{'image':'05_figures/paired_onset_ap_v0_1/paired_ap_bounds.png','opened_and_inspected':True,'all_sessions_and_macro_visible':True,'units_and_scope_legible':True},'execution_notes':['Two initial inspection commands referenced nonexistent source/plot paths; corrected after rg discovery. No source files changed.','Plot command initially used Python 3.13 with Python 3.14 binary plot dependencies and failed before output creation. Re-ran successfully with default Python 3.14. Numeric solver/checks use Python 3.13.','No external model weights downloaded or trained. No original source PDFs redistributed in this batch.'],'source_review_scope':{'P51':'NIST HTML page read through web tool','P52':'ACM publisher record and metadata only','moffat_2007':'Search/primary PDF text discovery; full technical comparison deferred'},'decision':'Verified AP extension and robust within-contract negative finding; novelty not established.'}
    (ROOT/'07_logs/parts_77_79_worklog.json').write_text(json.dumps(log,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'prior_artifacts_unchanged':checked,'source_register_prefix_preserved':True}))
if __name__=='__main__':main()
