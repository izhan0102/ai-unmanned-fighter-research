from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
import urllib.request,json,hashlib
root=Path('UFA_Research');out=root/'01_sources/web_archive';out.mkdir(exist_ok=True)
class Visible(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.parts=[]
 def handle_starttag(self,tag,attrs):
  if tag in {'script','style'}:self.skip+=1
 def handle_endtag(self,tag):
  if tag in {'script','style'}:self.skip=max(0,self.skip-1)
 def handle_data(self,value):
  if not self.skip and value.strip():self.parts.append(value.strip())
sources=[('S16','https://www.nasa.gov/image-article/x-56a-completes-flight-series/','html'),('S17','https://www.nasa.gov/aeronautics/x-56b-begins-new-flight-series/','html'),('P28','https://ntrs.nasa.gov/api/citations/20200002775','json'),('P29','https://ntrs.nasa.gov/api/citations/20220019228','json')]
def fetch(item):
 ident,url,kind=item;p=out/f'{ident}.{kind}'
 try:
  if p.exists():raise RuntimeError('Refusing to replace source')
  with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Academic provenance audit'}),timeout=50) as r:data=r.read()
  p.write_bytes(data)
  if kind=='html':
   parser=Visible();parser.feed(data.decode('utf-8',errors='replace'))
   (root/f'02_extractions/{ident}_web_text.txt').write_text('\n'.join(parser.parts),encoding='utf-8')
  else:
   payload=json.loads(data)
   selected={k:payload[k] for k in ['id','title','abstract','stiType','distribution','copyright','created','modified','submittedDate','distributionDate','meetings','downloads','downloadsAvailable','related','subjectCategories'] if k in payload}
   selected['_extraction_note']='Only fields actually present in archived record; omitted abstract is not fabricated; repository dates are not publication dates.'
   (root/f'02_extractions/{ident}_metadata.json').write_text(json.dumps(selected,indent=2),encoding='utf-8')
  return {'id':ident,'url':url,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'kind':kind,'status':'archived'}
 except Exception as error:return {'id':ident,'url':url,'status':'failed','error':str(error)}
with ThreadPoolExecutor(max_workers=4) as pool:rows=list(pool.map(fetch,sources))
(root/'07_logs/part_26_source_acquisition.json').write_text(json.dumps({'date':'2026-12-01','sources':rows},indent=2),encoding='utf-8');print(json.dumps(rows,indent=2))
