from pathlib import Path
from html.parser import HTMLParser
import urllib.request,json,hashlib
root=Path('UFA_Research');url='https://www.nasa.gov/intelligent-systems-division/discovery-and-systems-health/pcoe/pcoe-data-set-repository/'
with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Academic dataset provenance review'}),timeout=50) as response:data=response.read()
p=root/'01_sources/web_archive/S18.html'
if p.exists():raise RuntimeError('Refusing overwrite')
p.write_bytes(data)
class Text(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.parts=[];self.links=[]
 def handle_starttag(self,tag,attrs):
  if tag in {'script','style'}:self.skip+=1
  if tag=='a':self.links.extend(v for k,v in attrs if k=='href')
 def handle_endtag(self,tag):
  if tag in {'script','style'}:self.skip=max(0,self.skip-1)
 def handle_data(self,value):
  if not self.skip and value.strip():self.parts.append(value.strip())
parser=Text();parser.feed(data.decode('utf-8',errors='replace'))
text='\n'.join(parser.parts);(root/'02_extractions/S18_web_text.txt').write_text(text,encoding='utf-8')
links=[u for u in parser.links if any(x in u.lower() for x in ['zenodo','turbofan','cmapss','c-mapss'])]
(root/'07_logs/part_27_dataset_lead.json').write_text(json.dumps({'id':'S18','url':url,'date':'2026-12-01','sha256':hashlib.sha256(data).hexdigest(),'matching_links':links,'data_downloaded':False,'model_training':False,'status':'Candidate data-source audit only; no experiment selected'},indent=2),encoding='utf-8')
print(json.dumps(links[:12],indent=2))
