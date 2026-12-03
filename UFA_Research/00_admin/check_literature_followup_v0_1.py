"""Verify source identity, reading coverage and preservation of the compilation base."""
from pathlib import Path
from html.parser import HTMLParser
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1];LOCAL=ROOT.parent/'.local_runtime/literature_followup_v0_1';OUT=ROOT/'04_data/literature_followup_v0_1';COMP=ROOT/'09_compilation/v0_2'
sys.path.insert(0,str(ROOT.parent/'.local_runtime/pdfdeps'))
from pypdf import PdfReader
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class AuthorPage(HTMLParser):
    def __init__(self):super().__init__();self.href=None;self.items=[]
    def handle_starttag(self,t,a):
        if t=='a':self.href=dict(a).get('href')
    def handle_endtag(self,t):
        if t=='a':self.href=None
    def handle_data(self,t):
        if t.strip():self.items.append((t.strip(),self.href))

def main():
    acquisition=read(ROOT/'01_sources/artifact_metadata/S43_literature_followup_v0_1/acquisition.json')
    assert len(acquisition)==8
    for row in acquisition:
        if 'local_only' in row:
            p=Path(row['local_only']);assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
    inventory=read(OUT/'reading_supplement.json');k=inventory['P58'];p=ROOT.parent/k['local_only']
    assert sha(p)==k['sha256'] and len(PdfReader(p).pages)==8
    assert k['main_pages_read']==list(range(1,9)) and not k['supplement_acquired_or_read'] and not k['proofs_or_experiments_independently_reproduced']
    for row in k['complete_pages_visually_inspected']:assert sha(ROOT.parent/row['local_only'])==row['sha256']
    for page,digest in k['page_text_hashes'].items():assert sha(LOCAL/f'kim_page_{page}.txt')==digest
    old=read(ROOT/'04_data/closest_methods_review_v0_1/reading_inventory.json');p55=next(r for r in old['records'] if r['source_id']=='P55')
    assert sha(LOCAL/'nist_inferredAP.pdf')==p55['sha256']==inventory['P55_mirror']['sha256']
    assert len(PdfReader(LOCAL/'nist_inferredAP.pdf').pages)==4 and not inventory['P55_mirror']['additional_distinct_work'] and not inventory['P55_mirror']['resolves_P52_full_article']
    author_targets=[]
    for name in ('response_1.bin','response_2.bin'):
        parser=AuthorPage();parser.feed((LOCAL/name).read_text(encoding='utf-8',errors='replace'))
        first=next(i for i,(t,h) in enumerate(parser.items) if 'Estimating Average Precision with Incomplete and Imperfect Judgments' in t)
        last=next(i for i,(t,h) in enumerate(parser.items[first+1:],first+1) if t=='A Statistical Method for System Evaluation Using Incomplete Judgments')
        links=[h for t,h in parser.items[first:last] if h]
        assert links==['http://doi.acm.org/10.1145/1183614.1183633','bibinfo.html#YilmazAs06']
        author_targets.append({'local_page':name,'target_entry_links':links})
    for needle in ('dl.acm.org/doi/pdf','openreview.net/pdf','papers.ssrn.com/sol3/Delivery'):
        row=next(r for r in acquisition if needle in r['url']);assert row['status']==403
        assert Path(row['local_only']).read_bytes()[:5]!=b'%PDF-'
    assert next(r for r in acquisition if 'net.pku.edu.cn' in r['url'])['error']
    base=read(COMP/'base_snapshot.json')
    for row in base['files']:
        p=ROOT/row['path'];assert p.stat().st_size==row['bytes'] and sha(p)==row['sha256']
    assert sha(ROOT/'04_data/source_register.csv')==base['source_register_sha256']
    supplement=list(csv.DictReader((OUT/'source_supplement.csv').open(encoding='utf-8')))
    assert {r['source_id'] for r in supplement}=={'P58','P59','P55R','S43','P60'}
    metadata=read(OUT/'P59_metadata_only.json');assert not metadata['primary_full_text_read'] and not metadata['theorems_or_results_verified']
    decision=read(COMP/'readiness.json');assert decision['required_unresolved_leads']==['P52','S42','P59'] and decision['original_full_text_gaps_closed']==0
    assert decision['new_model_fits']==0 and not decision['numerical_results_changed'] and not decision['submission_ready'] and not decision['empirical_priority_established']
    assert decision['methodological_primary_works_read_at_recorded_scope']==old['reviewed_works']+1==7
    report={'date':'2026-12-04','all_passed':True,'retrieval_records_verified':8,'new_distinct_main_papers_read':1,'new_main_pages_read':8,'complete_pages_visually_inspected':2,'duplicate_NIST_mirror_verified':True,'original_full_text_gaps_closed':0,'required_open_priority_leads':['P52','S42','P59'],'author_target_entries_checked':author_targets,'base_compilation_files_unchanged':len(base['files']),'original_source_register_unchanged':True,'new_model_fits':0,'scope':'Source integrity and access/reading-status consistency; no novelty clearance, full-paper substitution or proof replication.'}
    (ROOT/'07_logs/part_89_literature_checks.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
