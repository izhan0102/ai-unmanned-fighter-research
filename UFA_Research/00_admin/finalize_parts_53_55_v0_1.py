"""Record bounded completion, source additions and preservation checks."""
from pathlib import Path
import csv,hashlib,io,json,re
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    log=ROOT/'07_logs/parts_53_55_worklog.json';assert not log.exists()
    manifest=json.loads((ROOT/'07_logs/manifest.json').read_text());register=ROOT/'04_data/source_register.csv';old=register.read_bytes()
    assert not any(r['id'] in {'P43','S37'} for r in csv.DictReader(io.StringIO(old.decode('utf-8-sig'))))
    buf=io.StringIO(newline='');w=csv.writer(buf);w.writerows([
        ['P43','UAV-SEAD - Kabaoglu and Sariel 2026','Research preprint; abstract only','https://arxiv.org/abs/2602.13900v1','2026-12-02','Part 55: abstract screened; full methods and PDF not reviewed; no telemetry acquired or external validation'],
        ['S37','UAV-SEAD creator dataset card and metadata','Creator record pinned revision 774a336a1d1d06b248927a35c2ea1f6869e9e1a4','https://huggingface.co/datasets/aykutkabaoglu/uav-flight-anomaly-dataset','2026-12-02','Part 55: card and API metadata plus first root listing page archived; label/population compatibility unresolved; no numeric telemetry inspected']])
    with register.open('ab') as stream:stream.write(buf.getvalue().encode('utf-8'))
    assert register.read_bytes()[:len(old)]==old
    preserved=0
    for row in manifest['files']:
        p=ROOT/row['path']
        if p==register or p==ROOT/'README.md':continue
        assert p.stat().st_size==row['bytes'] and sha(p.read_bytes())==row['sha256'],str(p)
        preserved+=1
    card=ROOT/'01_sources/artifact_metadata/S37_uav_sead/README_source.md';text=card.read_text(encoding='utf-8')
    counts={}
    for name in ['Normal','Mechanical and Electrical','External Position','Global Position','Altitude','Uncategorized']:
        match=re.search(r'^\| '+re.escape(name)+r' \| (\d+) \|',text,re.M);assert match;counts[name]=int(match[1])
    arithmetic={'source_sha256':sha(card.read_bytes()),'class_counts':counts,'sum':sum(counts.values()),'declared_annotated_count':1396,'difference':sum(counts.values())-1396,'interpretation':'Class exclusivity/version alignment not established; discrepancy is unresolved, not demonstrated data corruption.'}
    (ROOT/'07_logs/part_55_card_count_audit.json').write_text(json.dumps(arithmetic,indent=2)+'\n')
    visual={'reviewed':True,'method':'Rendered PNG inspected visually through view_image','findings':'All four mean bars and all 48 effects visible; units, common aggregation, proxy labels, negative effects and descriptive limitations legible; no clipping observed.','png_sha256':sha((ROOT/'05_figures/alfa_family_date_robustness_v0_1/robustness.png').read_bytes())}
    (ROOT/'05_figures/alfa_family_date_robustness_v0_1/visual_review.json').write_text(json.dumps(visual,indent=2)+'\n')
    report={'date':'2026-12-02','automated_assistance':'Codex assisted design, fixed statistical fits, independent calculations, creator-document screening, plots and documentation.','steps_completed':['Freeze same-corpus model-family and grouping robustness protocol before new fits','Add fixed logistic baseline and pass four synthetic solver fits','Complete 44 new study fits and two negative controls; reuse 24 prior fits','Reconstruct predictions and independently check metrics; render and inspect all-effect figure','Screen external dataset suitability; archive source evidence and document unresolved gates'],'new_study_fits':44,'synthetic_fixture_fits_separate':4,'prior_fits_reused_without_refitting':24,'new_llm_training_or_downloads':0,'qwen_weights_changed':False,'external_validation_performed':False,'novelty_established':False,'scope':'Offline public unarmed UAV data-policy evaluation; no combat system or operational flight/control implementation.','source_register_original_bytes':len(old),'source_register_original_sha256':sha(old),'source_register_prefix_preserved':True,'prior_manifest_artifacts_preserved_except_documented_index_and_register_updates':preserved,'verification_report':'07_logs/part_54_robustness_checks.json','external_gate':'03_notes/part_55_external_dataset_feasibility.md','next_evidence_needed':'Full external methods/annotation review and population reconciliation before a prospective independent dataset-policy audit.'}
    log.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
