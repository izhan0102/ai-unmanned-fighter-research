"""Record bounded completion, sources and preservation checks."""
from pathlib import Path
import csv,hashlib,io,json
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    output=ROOT/'07_logs/parts_56_60_worklog.json';assert not output.exists()
    manifest=json.loads((ROOT/'07_logs/manifest.json').read_text(encoding='utf-8'));register=ROOT/'04_data/source_register.csv';old=register.read_bytes()
    assert not any(r['id'] in {'P43-R56','S38','S39'} for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig'))))
    buffer=io.StringIO(newline='');writer=csv.writer(buffer);writer.writerows([
        ['P43-R56','UAV-SEAD methods and annotation semantics','Preprint HTML detailed Sections IV-VI and VIII review','https://arxiv.org/html/2602.13900v1','2026-12-02','Full HTML acquired; annotations and multilabel counts reviewed; physical measurements not independently verified'],
        ['S38','UAV-SEAD mapping and creator annotation-tool storage source','Pinned creator metadata and static tool source; no execution','https://github.com/aykutkabaoglu/ulog_annotation_tool/tree/3e1492fcd388dbb00b96ae2aed6f3ee1c28a00d6','2026-12-02','Mapping pinned dataset revision 774a336; static README licence and app review; dataset and tool licence declarations preserved separately'],
        ['S39','UAV-SEAD paginated inventory and paper-cited revision','Creator remote metadata; five tree pages and historical mapping','https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset/tree/774a336a1d1d06b248927a35c2ea1f6869e9e1a4','2026-12-02','3968 raw paths; historical mapping byte-equal and raw path sets equal; remote metadata only; optional README 404 and recovery retained']])
    with register.open('ab') as f:f.write(buffer.getvalue().encode('utf-8'))
    assert register.read_bytes()[:len(old)]==old
    preserved=0
    for entry in manifest['files']:
        path=ROOT/entry['path']
        if path in {register,ROOT/'README.md'}:continue
        assert path.stat().st_size==entry['bytes'] and sha(path.read_bytes())==entry['sha256'],str(path)
        preserved+=1
    figure=ROOT/'05_figures/uav_sead_metadata_v0_1/metadata_audit.png'
    (figure.parent/'visual_review.json').write_text(json.dumps({'reviewed':True,'method':'Rendered PNG inspected through view_image','findings':'Six classes and four join categories with counts, units and scope legible; no clipping observed. Final script derives unchanged join counts directly from result JSON.','png_sha256':sha(figure.read_bytes())},indent=2)+'\n')
    result={'date':'2026-12-02','automated_assistance':'Codex assisted source retrieval, static review, metadata audit, independent checker, plots and documentation.','completed_steps':['Review methods and annotation meaning','Inspect pinned annotation schema and count records','Reconcile class totals, full path inventory and historical revision','Independently verify joins and distinguish empty from nonempty repeated remote identities','Document evidence gates and second-corpus readiness case study'],'study_model_fits':0,'llm_training_or_downloads':0,'telemetry_downloaded':False,'external_predictive_validation':False,'novelty_established':False,'source_register_original_bytes':len(old),'source_register_original_sha256':sha(old),'source_register_prefix_preserved':True,'prior_artifacts_preserved_except_documented_index_and_register':preserved,'initial_failures_retained':['Optional historical README HTTP 404; separate acquisition recovery','Checker default decoding mishandled non-ASCII paths; explicit UTF-8 fix without weakening assertion'],'audit_refinement':'Initial v0_1 outputs retained; v0_2 separates zero-size objects from nonempty duplicates','scope':'Offline public unarmed UAV dataset readiness and reproducibility; no flight control or combat capability.','decision_note':'03_notes/part_60_external_experiment_decision.md','checker':'07_logs/part_59_metadata_checks.json'}
    output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
