from pathlib import Path
import urllib.request,hashlib,json,sys,shutil,subprocess
root=Path('UFA_Research')
for folder in ['pdfdeps','plotdeps']:sys.path.insert(0,str(Path('.local_runtime',folder).resolve()))
import pypdf
url='https://arxiv.org/pdf/2107.07511v6';p=root/'01_sources/papers/P33.pdf'
if p.exists():raise RuntimeError('Refusing overwrite')
with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Academic assumptions review'}),timeout=60) as response:data=response.read()
p.write_bytes(data);reader=pypdf.PdfReader(p)
(root/'02_extractions/P33_reading.txt').write_text('\n\n'.join(f'=== PDF PAGE {i+1} ===\n'+page.extract_text() for i,page in enumerate(reader.pages)),encoding='utf-8')
(root/'07_logs/part_28_foundation_source.json').write_text(json.dumps({'id':'P33','url':url,'sha256':hashlib.sha256(data).hexdigest(),'pages':len(reader.pages),'review':'Selected split-conformal assumptions/recipe only'},indent=2),encoding='utf-8')
out=root/'02_extractions/part_28_review_pages';out.mkdir(exist_ok=True)
for ident,n in [('P30',7),('P31',4),('P31',7),('P32',2),('P33',2)]:
 subprocess.run([shutil.which('pdftoppm'),'-f',str(n),'-l',str(n),'-singlefile','-scale-to','1500','-png',str(root/f'01_sources/papers/{ident}.pdf'),str(out/f'{ident}_page_{n:02}')],check=True,capture_output=True)
print('Archived foundation source and rendered five selected pages.')
