"""Record contribution decision and preserve prior evidence."""
from pathlib import Path
import csv,hashlib,io,json
ROOT=Path(__file__).resolve().parents[1]
def sha(b):return hashlib.sha256(b).hexdigest()
def main():
    path=ROOT/'07_logs/parts_61_65_worklog.json';assert not path.exists()
    register=ROOT/'04_data/source_register.csv';original=register.read_bytes();manifest=json.loads((ROOT/'07_logs/manifest.json').read_text(encoding='utf-8'))
    assert not any(r['id'] in {'P44','P45','P46','P47','S40'} for r in csv.DictReader(io.StringIO(original.decode('utf-8-sig'))))
    stream=io.StringIO(newline='');w=csv.writer(stream);w.writerows([
      ['P44','Current Time Series Anomaly Detection Benchmarks are Flawed - Wu and Keogh','Primary arXiv v5 abstract screen','https://arxiv.org/abs/2009.13807v5','2026-12-02','Part 62: abstract only; general benchmark-quality overlap; no full methods or reproduction'],
      ['P45','The Elephant in the Room / TSB-AD - Liu and Paparrizos','Official NeurIPS 2024 abstract screen','https://papers.nips.cc/paper_files/paper/2024/hash/c3f3c690b7a99fba16d0efd35cb83b2c-Abstract-Datasets_and_Benchmarks_Track.html','2026-12-02','Part 62: dataset integrity and evaluation overlap; no implementation or scores reproduced'],
      ['P46','Deep Positive-Unlabeled Anomaly Detection - Takahashi et al.','arXiv v3 abstract and Sections 1-2 targeted review','https://arxiv.org/html/2405.18929v3','2026-12-02','Part 62: existing contaminated-unlabelled/PU research; theory and experiments not independently verified; 2027 issue date not used as prior-publication date'],
      ['P47','uavews 0.1.0-Rehearsal - Torstensson et al.','Publisher provenance/limitations targeted review','https://doi.org/10.3390/data11090247','2026-12-02','Part 62: evidence and provenance structures are related work; synthetic different task; no sensing implementation examined'],
      ['S40','Bounded novelty-decision primary source snapshots','Selected primary HTML bodies and search-scope log','https://arxiv.org/abs/2009.13807v5','2026-12-02','Parts 61-65: five source bodies hashed; ten queries logged; not systematic review or proof of priority']])
    with register.open('ab') as f:f.write(stream.getvalue().encode('utf-8'))
    assert register.read_bytes()[:len(original)]==original
    preserved=0
    for row in manifest['files']:
        p=ROOT/row['path']
        if p in {register,ROOT/'README.md'}:continue
        assert p.stat().st_size==row['bytes'] and sha(p.read_bytes())==row['sha256'],str(p)
        preserved+=1
    result={'date':'2026-12-02','automated_assistance':'Codex assisted bounded literature search, source screening, evidence matrix, exact class-mass calculations, independent arithmetic checks and contribution decision.','completed_steps':['Define precise candidate contribution','Compare nine closest primary/software sources','Map eight claims to evidence and calculate unresolved class-mass confound','Design one falsifiable fixed-control study without fitting it','Record explicit no-go for a novel method and conditional empirical continuation'],'new_model_fits':0,'new_llm_training_or_downloads':0,'telemetry_acquired':False,'external_predictive_validation':False,'novelty_established':False,'method_claim':'NO_GO','continuation':'One bounded class-mass control; 36 planned fits are not executed results','prior_artifacts_preserved_except_documented_index_and_register':preserved,'source_register_original_bytes':len(original),'source_register_original_sha256':sha(original),'source_register_prefix_preserved':True,'decision':'04_data/novelty_decision_v0_1/decision.json','check_report':'07_logs/part_65_decision_evidence_checks.json','scope':'Offline public unarmed UAV dataset evaluation; no autonomous combat or flight-control implementation.'}
    path.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
