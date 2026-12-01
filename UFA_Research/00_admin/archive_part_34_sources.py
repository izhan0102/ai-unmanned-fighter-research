"""Archive two primary prior-art sources; refuse replacements."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import hashlib,json,sys,urllib.request
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/pdfdeps'))
from pypdf import PdfReader

ITEMS=[('P34','https://arxiv.org/pdf/2606.31600v1'),
       ('P35','https://journal.hmjournals.com/index.php/JAIMLNN/article/download/6673/4910')]


def acquire(item):
    ident,url=item;path=ROOT/f'01_sources/papers/{ident}.pdf'
    if path.exists():raise RuntimeError('Refusing source overwrite')
    request=urllib.request.Request(url,headers={'User-Agent':'Academic literature review; source provenance archive'})
    with urllib.request.urlopen(request,timeout=45) as response:
        data=response.read();resolved=response.url
    assert data.startswith(b'%PDF'),f'{ident}: non-PDF response'
    path.write_bytes(data);reader=PdfReader(path)
    text='\n\n'.join(f'=== PDF PAGE {i+1} ===\n'+page.extract_text() for i,page in enumerate(reader.pages))
    (ROOT/f'02_extractions/{ident}_reading.txt').write_text(text,encoding='utf-8')
    return dict(id=ident,url=url,resolved_url=resolved,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data),pages=len(reader.pages))


if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(acquire,ITEMS))
    (ROOT/'07_logs/part_34_source_acquisition.json').write_text(json.dumps(dict(date='2026-12-01',sources=rows,
        scope='Extraction is not full reading; targeted reading and visual review recorded separately.'),indent=2))
    print(json.dumps(rows,indent=2))
