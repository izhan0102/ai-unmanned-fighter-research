from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import urllib.request,json,hashlib,sys
ROOT=Path('UFA_Research')
for d in ['pdfdeps','plotdeps']:sys.path.insert(0,str(Path('.local_runtime',d).resolve()))
import pypdf
sources={'P24':('https://homes.cs.washington.edu/~mernst/teaching/6.893/readings/necula-popl97.pdf',None),'P25':('https://aclanthology.org/2021.emnlp-main.608.pdf','https://aclanthology.org/2021.emnlp-main.608.bib'),'P26':('https://arxiv.org/pdf/2403.01632v1',None),'P27':('https://ntrs.nasa.gov/api/citations/20220015734/downloads/tm-rta-guidance.pdf',None)}
def get(url):
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Academic research review'}),timeout=60) as r:return r.read()
def run(item):
 ident,(url,bib)=item;p=ROOT/f'01_sources/papers/{ident}.pdf'
 try:
  if p.exists():raise RuntimeError('Refusing to replace an existing source')
  data=get(url)
  if not data.startswith(b'%PDF'):raise ValueError('Not PDF')
  p.write_bytes(data);reader=pypdf.PdfReader(p)
  (ROOT/f'02_extractions/{ident}_reading.txt').write_text('\n\n'.join(f'=== PDF PAGE {i+1} ===\n'+page.extract_text() for i,page in enumerate(reader.pages)),encoding='utf-8')
  if bib:(ROOT/f'01_sources/bibliography/{ident}.bib').write_bytes(get(bib).rstrip()+b'\n')
  return {'id':ident,'url':url,'pages':len(reader.pages),'sha256':hashlib.sha256(data).hexdigest(),'status':'archived; review scope to be recorded separately'}
 except Exception as e:return {'id':ident,'url':url,'error':str(e)}
with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(run,sources.items()))
(ROOT/'07_logs/part_21_source_acquisition.json').write_text(json.dumps({'date':'2026-12-01','pypdf':pypdf.__version__,'sources':rows},indent=2),encoding='utf-8');print(json.dumps(rows,indent=2))
