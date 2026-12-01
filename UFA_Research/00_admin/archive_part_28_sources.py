from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import urllib.request,json,hashlib,io,zipfile,sys
root=Path('UFA_Research')
for folder in ['pdfdeps','plotdeps']:sys.path.insert(0,str(Path('.local_runtime',folder).resolve()))
import pypdf
with zipfile.ZipFile('.local_runtime/data_audit/NASA_PCoE_turbofan_dataset_6.zip') as outer:inner=outer.read(next(n for n in outer.namelist() if n.endswith('CMAPSSData.zip')))
with zipfile.ZipFile(io.BytesIO(inner)) as z:embedded=z.read('Damage Propagation Modeling.pdf')
items=[('P30','NASA-linked dataset archive / Damage Propagation Modeling.pdf',embedded),('P31','https://arxiv.org/pdf/2212.14612v1',None),('P32','https://arxiv.org/pdf/2611.28759v1',None)]
def acquire(item):
 ident,url,data=item;p=root/f'01_sources/papers/{ident}.pdf'
 if p.exists():raise RuntimeError('Refusing source replacement')
 if data is None:
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Academic baseline literature review'}),timeout=60) as response:data=response.read()
 assert data.startswith(b'%PDF');p.write_bytes(data)
 reader=pypdf.PdfReader(p)
 (root/f'02_extractions/{ident}_reading.txt').write_text('\n\n'.join(f'=== PDF PAGE {i+1} ===\n'+page.extract_text() for i,page in enumerate(reader.pages)),encoding='utf-8')
 return {'id':ident,'source':url,'sha256':hashlib.sha256(data).hexdigest(),'pages':len(reader.pages)}
with ThreadPoolExecutor(max_workers=3) as pool:rows=list(pool.map(acquire,items))
(root/'07_logs/part_28_source_acquisition.json').write_text(json.dumps({'date':'2026-12-01','sources':rows,'review_scope':'Targeted methods/assumptions; reading scope recorded separately'},indent=2),encoding='utf-8');print(json.dumps(rows,indent=2))
