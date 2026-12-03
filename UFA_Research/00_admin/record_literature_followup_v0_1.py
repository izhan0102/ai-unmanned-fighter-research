"""Bind retrieved primary sources, failed accesses and an immutable literature delta."""
from pathlib import Path
from datetime import datetime,timezone
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];LOCAL=ROOT.parent/'.local_runtime/literature_followup_v0_1'
OUT=ROOT/'04_data/literature_followup_v0_1';META=ROOT/'01_sources/artifact_metadata/S43_literature_followup_v0_1';COMP=ROOT/'09_compilation/v0_2'
sys.path.insert(0,str(ROOT.parent/'.local_runtime/pdfdeps'))
from pypdf import PdfReader
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def table(p,rows):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def main():
    assert not OUT.exists() and not META.exists();OUT.mkdir();META.mkdir()
    acquisition=read(LOCAL/'acquisition.json')
    for r in acquisition:
        if 'local_only' in r:
            p=Path(r['local_only']);assert p.stat().st_size==r['bytes'] and sha(p)==r['sha256']
    save(META/'acquisition.json',acquisition)
    prior=read(ROOT/'04_data/closest_methods_review_v0_1/reading_inventory.json')
    p55=next(r for r in prior['records'] if r['source_id']=='P55')
    mirror=LOCAL/'nist_inferredAP.pdf';kim=LOCAL/'kim_2022.pdf'
    assert sha(mirror)==p55['sha256'] and mirror.stat().st_size==p55['bytes'] and len(PdfReader(mirror).pages)==4
    reader=PdfReader(kim);assert len(reader.pages)==8 and 'Towards a Rigorous Evaluation' in str(reader.metadata.get('/Title',''))
    inventory={'date':'2026-12-04','new_distinct_primary_main_papers_read':1,'new_main_paper_pages_read':8,'new_primary_experiments_reproduced':0,'new_model_fits':0,'P58':{'title':reader.metadata.get('/Title'),'authors':reader.metadata.get('/Author'),'publisher_url':'https://cdn.aaai.org/ojs/20680/20680-13-24693-1-2-20220628.pdf','doi':'10.1609/aaai.v36i7.20680','local_only':str(kim.relative_to(ROOT.parent)),'bytes':kim.stat().st_size,'sha256':sha(kim),'main_pages_read':list(range(1,9)),'supplement_acquired_or_read':False,'complete_pages_visually_inspected':[{'pdf_page':i,'sha256':sha(LOCAL/f'kim_render-{i}.png'),'local_only':str((LOCAL/f'kim_render-{i}.png').relative_to(ROOT.parent))} for i in (3,4)],'page_text_hashes':{str(i):sha(LOCAL/f'kim_page_{i}.txt') for i in range(1,9)},'proofs_or_experiments_independently_reproduced':False},'P55_mirror':{'url':'https://trec.nist.gov/data/terabyte/06/inferredAP.pdf','bytes':mirror.stat().st_size,'sha256':sha(mirror),'pages':4,'same_bytes_as_prior_P55':True,'additional_distinct_work':False,'resolves_P52_full_article':False}}
    save(OUT/'reading_supplement.json',inventory)
    supplement=[
      {'source_id':'P58','title':inventory['P58']['title'],'url':inventory['P58']['publisher_url'],'review_scope':'All eight publisher main-paper pages read; PDF pages 3 and 4 visually inspected; appendix not acquired','status':'PRIMARY_MAIN_TEXT_REVIEWED'},
      {'source_id':'P59','title':'Contaminated by Construction: Training Contamination and Sampling Granularity Decide Which Anomaly Detector Wins','url':'https://ssrn.com/abstract=7415960','review_scope':'Indexed primary metadata and abstract only; ordinary PDF request HTTP 403','status':'NEW_UNRESOLVED_PRIORITY_LEAD'},
      {'source_id':'P55R','title':'NIST-hosted mirror of the previously reviewed inferred AP note','url':'https://trec.nist.gov/data/terabyte/06/inferredAP.pdf','review_scope':'Byte identity to prior P55 and four-page count verified; not another paper or P52','status':'DUPLICATE_CONTENT_CONFIRMED'},
      {'source_id':'S43','title':'Primary literature retrieval follow up','url':'https://www.khoury.northeastern.edu/home/jaa/papers/chron.html','review_scope':'Two primary author pages inspected; direct ACM and OpenReview requests blocked; university mirror DNS failed','status':'ACCESS_AUDIT'},
      {'source_id':'P60','title':'Estimating average precision when judgments are incomplete','url':'https://doi.org/10.1007/s10115-007-0101-7','review_scope':'Publisher preview only; no full text; optional related extension, not a substitute for P52','status':'OPTIONAL_UNREVIEWED_RELATED_WORK'}]
    table(OUT/'source_supplement.csv',supplement)
    save(OUT/'P59_metadata_only.json',{'date':'2026-12-04','primary_listing_url':'https://papers.ssrn.com/sol3/Delivery.cfm?abstractid=7415960','acquisition_channel':'Indexed primary SSRN search result; direct PDF HTTP 403','authors':['Hossein Tabasi','Gaurav Gupta'],'date_written':'2026-08-31','date_posted':'2026-09-11','listed_pages':18,'doi':'10.2139/ssrn.7415960','primary_full_text_read':False,'theorems_or_results_verified':False,'priority_status':'UNRESOLVED_POTENTIALLY_CLOSE','abstract_topic_only':'Training contamination, sampling granularity and detector ranking; this abstract-level overlap does not establish method equivalence.'})
    save(OUT/'author_link_audit.json',{'retrieved_primary_pages':['https://www.khoury.northeastern.edu/home/jaa/papers/chron.html','https://www.khoury.northeastern.edu/home/jaa/IIS-0534482/'],'target_title':'Estimating Average Precision with Incomplete and Imperfect Judgments','observed_links_for_target':[{'text':'publisher link','href':'http://doi.acm.org/10.1145/1183614.1183633'},{'text':'bibliographic info','href':'bibinfo.html#YilmazAs06'}],'target_entry_direct_pdf_link_found':False,'scope':'Only the retrieved target entries, not a proof that no author copy exists elsewhere.'})
    save(OUT/'search_scope.json',{'date':'2026-12-04','systematic_or_exhaustive_search':False,'selected_queries':['"Bag Design for Model Evaluation from Aggregate Labels"','"R5trgSDrJp" pdf','"Estimating average precision with incomplete and imperfect judgments" pdf','"Estimating average precision with incomplete and imperfect judgments" site:ccs.neu.edu','"Estimating average precision with incomplete and imperfect judgments" site:khoury.northeastern.edu','"Estimating average precision" "imperfect" "pdf" site:discovery.ucl.ac.uk','"Towards a Rigorous Evaluation of Time-series Anomaly Detection" arxiv','"anomaly detection" "training contamination" "time series" arxiv','"Contaminated by Construction: Training Contamination and Sampling Granularity Decide Which Anomaly Detector Wins"'],'secondary_discovery_not_method_evidence':['https://acceptodds.com/papers/iclr2027-61719','https://www.sciweavers.org/publications/estimating-average-precision-incomplete-and-imperfect-judgments'],'challenge_bypass':False,'messages_sent':0,'paid_access_purchased':False})
    delta=[{'source_id':'P58','reading_status':'Eight main-paper pages read','comparison_role':'Established evaluation-bias context; different objective','allowed_change':'Expand attribution context only; retain completed ranking protocols','not_established':'Priority for project-specific empirical findings'},
           {'source_id':'P59','reading_status':'Indexed primary abstract only; full text blocked','comparison_role':'Potential training-label overlap requires methods review','allowed_change':'Add unresolved priority lead','not_established':'Equivalence, distinction, theorem validity or project novelty'},
           {'source_id':'P52','reading_status':'Full target unread; mirror is prior P55','comparison_role':'Existing access gap remains','allowed_change':'Record author links and duplicate mirror','not_established':'Full CIKM review'},
           {'source_id':'S42','reading_status':'Primary full text blocked','comparison_role':'Existing access gap remains','allowed_change':'Retain unknown methods; secondary copy excluded','not_established':'Verified paired method capabilities or priority'}]
    table(COMP/'comparison_delta.csv',delta)
    base=ROOT/'09_compilation/v0_1'
    save(COMP/'base_snapshot.json',{'base_version':'0.1','files':[{'path':str(p.relative_to(ROOT)).replace('\\','/'),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(base.iterdir()) if p.is_file()],'source_register_sha256':sha(ROOT/'04_data/source_register.csv'),'base_modified':False})
    save(COMP/'readiness.json',{'date':'2026-12-04','version':'0.2','change_scope':'Literature-only addendum to frozen v0.1 evidence outline','new_distinct_primary_main_readings':1,'methodological_primary_works_read_at_recorded_scope':7,'original_full_text_gaps_closed':0,'new_unresolved_priority_lead':'P59','required_unresolved_leads':['P52','S42','P59'],'optional_preview_only_extension':'P60','novel_method_claim':'NO_GO_ON_CURRENT_EVIDENCE','empirical_priority_established':False,'submission_ready':False,'full_manuscript_written':False,'new_model_fits':0,'numerical_results_changed':False,'next_access_action':'Use a new permitted public primary location or a user-supplied lawful copy; do not repeat blocked requests without new evidence.'})
    save(OUT/'recording_provenance.json',{'date':'2026-12-04','recorded_utc':datetime.now(timezone.utc).isoformat(),'script_sha256':sha(Path(__file__)),'local_acquisition_sha256':sha(LOCAL/'acquisition.json'),'primary_main_paper_count_increase':1,'mirror_count_increase':0,'new_model_fits':0})
    print(json.dumps({'new_main_paper_pages_read':8,'new_distinct_main_readings':1,'original_access_gaps_closed':0,'required_unresolved_leads':['P52','S42','P59'],'base_compilation_files_bound':len(read(COMP/'base_snapshot.json')['files'])},indent=2))

if __name__=='__main__':main()
