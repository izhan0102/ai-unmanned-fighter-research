from pathlib import Path
import urllib.request,json,hashlib,sys
from concurrent.futures import ThreadPoolExecutor
root=Path('UFA_Research')
for folder in ['pdfdeps','plotdeps']:sys.path.insert(0,str(Path('.local_runtime',folder).resolve()))
import pypdf

def acquire(ident):
 meta=json.loads((root/f'01_sources/web_archive/{ident}.json').read_text())
 download=meta['downloads'][0];url='https://ntrs.nasa.gov'+download['links']['original'];p=root/f'01_sources/papers/{ident}.pdf'
 if p.exists():raise RuntimeError('Refusing to replace source')
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Academic limitations review'}),timeout=60) as response:data=response.read()
 assert data.startswith(b'%PDF');p.write_bytes(data)
 reader=pypdf.PdfReader(p)
 (root/f'02_extractions/{ident}_reading.txt').write_text('\n\n'.join(f'=== PDF PAGE {i+1} ===\n'+page.extract_text() for i,page in enumerate(reader.pages)),encoding='utf-8')
 return {'id':ident,'url':url,'sha256':hashlib.sha256(data).hexdigest(),'pages':len(reader.pages),'review_scope':'Selected limitations/conclusions/data statements to be logged separately'}
with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(acquire,['P28','P29']))
(root/'07_logs/part_27_source_acquisition.json').write_text(json.dumps({'date':'2026-12-01','pypdf':pypdf.__version__,'sources':rows},indent=2),encoding='utf-8');print(json.dumps(rows,indent=2))
