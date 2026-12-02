"""Bounded primary thesis acquisition for local reading; no full-text redistribution."""
from pathlib import Path
from urllib.request import Request,urlopen
from datetime import datetime,timezone
import sys,json,hashlib
ROOT=Path(__file__).resolve().parents[1];LOCAL=ROOT.parent/'.local_runtime/imprecise_auc_primary_v0_1'
def main():
    assert not (ROOT/'07_logs/part_75_primary_thesis_acquisition.json').exists();url='https://lirias.kuleuven.be/retrieve/60677580-6862-41d5-b78e-7b43b6f88ac1';path=LOCAL/'Vandervorst_2024_thesis.pdf'
    if path.exists():
        body=path.read_bytes();mechanism='Bounded .NET HttpClient stream using default Windows TLS certificate validation'
    else:
        LOCAL.mkdir(exist_ok=True)
        with urlopen(Request(url,headers={'User-Agent':'StudentResearchPrimaryReview/1.0'}),timeout=60) as response:body=response.read(20_000_001)
        path.write_bytes(body);mechanism='Python urllib default TLS'
    assert len(body)<=20_000_000 and body.startswith(b'%PDF');sys.path.insert(0,str(ROOT.parent/'.local_runtime/pdfdeps'));from pypdf import PdfReader
    reader=PdfReader(path);selected=[0,53,54,55,60,61,62,63,64,65,66];texts=[]
    for i in selected:texts.append(f'=== PDF PAGE {i+1} ===\n'+(reader.pages[i].extract_text() or ''))
    (LOCAL/'selected_reading.txt').write_text('\n\n'.join(texts),encoding='utf-8')
    result={'accessed_utc':datetime.now(timezone.utc).isoformat(),'url':url,'local_pdf_path':str(path),'bytes':len(body),'sha256':hashlib.sha256(body).hexdigest(),'pdf_pages':len(reader.pages),'selected_text_pages_1_based':[i+1 for i in selected],'acquisition_mechanism':mechanism,'initial_access_failures':['Python urllib local issuer certificate verification error','HEAD response omitted a confirmed length; unbounded transfer was refused','Web PDF screenshots returned access errors'],'tls_certificate_validation_disabled':False,'review_status':'Selected text extracted; relevant-page rendering and reading recorded separately','redistribution':'Full thesis, extraction and renders stay in ignored local runtime. Only bibliographic metadata, access hash and short analysis notes enter Git.','source_type':'Primary university dissertation, not a claim of independently reproduced methods'}
    (ROOT/'07_logs/part_75_primary_thesis_acquisition.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps(result,indent=2))
if __name__=='__main__':main()
