from pathlib import Path
import urllib.request,json,hashlib,csv,io
from html.parser import HTMLParser
root=Path('UFA_Research');out=root/'01_sources/web_archive';out.mkdir(exist_ok=True)
class Visible(HTMLParser):
 def __init__(self):super().__init__();self.skip=0;self.parts=[]
 def handle_starttag(self,tag,attrs):
  if tag in {'script','style'}:self.skip+=1
 def handle_endtag(self,tag):
  if tag in {'script','style'}:self.skip=max(0,self.skip-1)
 def handle_data(self,data):
  if not self.skip and data.strip():self.parts.append(data.strip())
sources=[('S14','Introducing the X-56A MUTT: Who Let the Dog Out?','https://www.nasa.gov/aeronautics/introducing-the-x-56a-mutt-who-let-the-dog-out/','2012-03-06','P200'),('S15','X-56A Multi-Utility Technology Testbed','https://www.nasa.gov/aeronautics/x-56a-mutt/','2014-01-23','P400')]
log=[];records=[]
for ident,title,url,date,guard in sources:
 req=urllib.request.Request(url,headers={'User-Agent':'Academic primary-source provenance review'})
 with urllib.request.urlopen(req,timeout=50) as response:data=response.read()
 assert guard.encode() in data
 (out/f'{ident}.html').write_bytes(data)
 visible=Visible();visible.feed(data.decode('utf-8',errors='replace'))
 (root/f'02_extractions/{ident}_web_text.txt').write_text('\n'.join(visible.parts),encoding='utf-8')
 log.append({'id':ident,'url':url,'article_date':date,'retrieved_local_date':'2026-12-01','sha256':hashlib.sha256(data).hexdigest(),
 'review_scope':'Historical article body; not page navigation; no current-aircraft configuration inference','guard_present':guard})
 records.append([ident,title,'NASA historical primary programme article',url,'2026-12-01','Article body reviewed and HTML/text archived; dated description; no aircraft model/calculations or current-configuration claim; Part 25'])
p=root/'04_data/source_register.csv';data=p.read_bytes();assert not any((ident+',').encode() in data for ident,*_ in sources)
buf=io.StringIO(newline='');csv.writer(buf,lineterminator='\n').writerows(records);p.write_bytes(data+buf.getvalue().encode('utf-8'))
(root/'07_logs/part_25_aircraft_source_acquisition.json').write_text(json.dumps({'sources':log,'blocked_primary_leads':['https://www.wpafb.af.mil/News/Article-Display/Article/399636/afrl-flight-research-vehicle-designated-x-56a/','https://www.wpafb.af.mil/News/Article-Display/Article/819368/x-56a-technology-demonstrator-achieves-first-flight/'],'blocked_status':'Browser retrieval 403; not treated as full-text reviewed evidence'},indent=2),encoding='utf-8')
print('Archived two dated NASA source articles; aircraft modelling remains unperformed.')
