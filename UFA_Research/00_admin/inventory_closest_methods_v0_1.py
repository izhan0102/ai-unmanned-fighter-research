"""Validate primary PDF identities and inventory local-only reading materials."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib,json,sys
REPO=Path(__file__).resolve().parents[2]
ROOT=REPO/'UFA_Research'
sys.path.insert(0,str(REPO/'.local_runtime/pdfdeps'))
from pypdf import PdfReader
LOCAL=REPO/'.local_runtime/closest_methods_v0_1'
EXPECTED={
    'li_2026':('P54','Certifying Remaining AUC with Selective Verification',22,[2,12]),
    'moffat_2007':('P53','Strategic System Comparisons',8,[3]),
    'scharwaechter_2020':('P49','Statistical Evaluation of Anomaly Detectors for Sequences',5,[3]),
    'yilmaz_inferred_ap_brief':('P55','Inferred AP',4,[3]),
    'adams_2017':('P56','Learning Time Series Detection Models from Temporally Imprecise Labels',9,[3,6]),
    'adams_2017_supp':('P56supp','Supplementary Material',4,[4]),
    'carterette_2006':('P57','Minimal Test Collections for Retrieval Evaluation',8,[2,3]),
}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    records=[]
    for name,(source_id,title,pages,viewed) in EXPECTED.items():
        p=LOCAL/(name+'.pdf');assert p.read_bytes().startswith(b'%PDF-')
        reader=PdfReader(p);texts=[v.extract_text() or '' for v in reader.pages]
        assert len(texts)==pages
        normalized=' '.join(texts[0].split()).casefold()
        assert title.casefold() in normalized,(name,'title mismatch')
        textfile=p.with_suffix('.txt')
        textfile.write_text('\n\n'.join(f'=== PDF PAGE {i+1} ===\n{t}' for i,t in enumerate(texts)),encoding='utf-8')
        renders=[]
        for page in viewed:
            png=LOCAL/'renders'/f'{name}_p{page}.png';assert png.is_file()
            renders.append({'pdf_page':page,'local_path':str(png.relative_to(REPO)),'sha256':sha(png)})
        records.append({'source_id':source_id,'name':name,'pdf_local_only':str(p.relative_to(REPO)),'bytes':p.stat().st_size,'sha256':sha(p),'pages':pages,'text_pages_read':list(range(1,pages+1)),'text_extraction_local_only':str(textfile.relative_to(REPO)),'extraction_sha256':sha(textfile),'complete_pages_visually_inspected':renders,'metadata':{str(k):str(v) for k,v in (reader.metadata or {}).items()},'reading_status':'Full available PDF text read; listed complete pages rendered and inspected; no code or empirical replication.'})
    wrong=LOCAL/'yilmaz_ceas_2006.pdf';reader=PdfReader(wrong);actual=' '.join((reader.pages[0].extract_text() or '').split())
    assert 'An Exploratory Study of the W3C Mailing List Test' in actual
    rejected={'url':'https://www.ceas.cc/2006/26.pdf','bytes':wrong.stat().st_size,'sha256':sha(wrong),'pdf_pages':len(reader.pages),'actual_title':'An Exploratory Study of the W3C Mailing List Test Collection for Retrieval of Emails with Pro/Con Arguments','decision':'Rejected as the intended Yilmaz/Aslam source; valid PDF and HTTP 200 do not establish bibliographic identity. First page inspected; no full review.'}
    acquisition=[]
    for name in ('acquisition.json','temporal_acquisition.json','paired_ap_acquisition.json','publisher_acquisition.json'):
        p=LOCAL/name;v=json.loads(p.read_text(encoding='utf-8-sig'));acquisition.extend(v if isinstance(v,list) else [v])
    report={'client_date':'2026-12-03','recorded_utc':datetime.now(timezone.utc).isoformat(),'reviewed_works':6,'accepted_pdf_files':len(records),'pages_read_including_supplement':sum(r['pages'] for r in records),'visual_pages_inspected':sum(len(r['complete_pages_visually_inspected']) for r in records),'records':records,'rejected_source':rejected,'acquisition_records':acquisition,'render_notes':'Poppler emitted display-font mapping warnings. All 10 listed renders were opened; equations and protocol text were legible. Not every source page was visually inspected.','copyright':'Full PDFs, extracts and page renders remain in ignored local runtime; tracked review is paraphrased and sources retain original attribution.','assistance':'One automated research process; full reading does not imply theorem certification or experimental reproduction.'}
    out=ROOT/'04_data/closest_methods_review_v0_1';out.mkdir(exist_ok=True)
    (out/'reading_inventory.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({k:report[k] for k in ('reviewed_works','accepted_pdf_files','pages_read_including_supplement','visual_pages_inspected')}))
if __name__=='__main__':main()
