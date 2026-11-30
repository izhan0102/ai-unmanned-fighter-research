import pathlib,urllib.request,json,hashlib,datetime
p=pathlib.Path('UFA_Research')
sources=[('P01','https://arxiv.org/pdf/1702.01135'),('P02','https://arxiv.org/pdf/1912.07084'),('P03','https://ntrs.nasa.gov/api/citations/20240007986/downloads/DASC_submit_slagel_v01.pdf')]
log=[]
for sid,url in sources:
 try:
  req=urllib.request.Request(url,headers={'User-Agent':'Academic literature research/1.0'})
  with urllib.request.urlopen(req,timeout=35) as r: data=r.read()
  if not data.startswith(b'%PDF'): raise ValueError('Response is not a PDF')
  dest=p/'01_sources/papers'/f'{sid}.pdf'; dest.write_bytes(data)
  import pymupdf
  d=pymupdf.open(dest); (p/'02_extractions'/f'{sid}.txt').write_text('\n\n'.join(f'=== PAGE {i+1} ===\n'+pg.get_text() for i,pg in enumerate(d)),encoding='utf-8')
  log.append({'id':sid,'url':url,'result':'downloaded','pages':len(d),'sha256':hashlib.sha256(data).hexdigest()})
 except Exception as e: log.append({'id':sid,'url':url,'result':'failed','error':str(e)})
(p/'07_logs/downloads.json').write_text(json.dumps(log,indent=2),encoding='utf-8')
print(json.dumps(log,indent=2))
