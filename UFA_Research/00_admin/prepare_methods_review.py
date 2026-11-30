from pathlib import Path
import sys,shutil,subprocess,json,concurrent.futures,importlib.metadata
ROOT=Path('UFA_Research')
for d in ['pdfdeps','plotdeps']: sys.path.insert(0,str((Path('.local_runtime')/d).resolve()))
import pypdf
out=ROOT/'02_extractions/methods_review_pages';out.mkdir(exist_ok=True)
pages={'P18':[3,5],'P19':[5,7],'P20':[4,8],'P21':[3,5],'P22':[4,13],'P23':[4,6]}
exe=shutil.which('pdftoppm')
def render(item):
 p,n=item; dest=out/f'{p}_page_{n:02}'
 subprocess.run([exe,'-f',str(n),'-l',str(n),'-singlefile','-scale-to','1500','-png',str(ROOT/f'01_sources/papers/{p}.pdf'),str(dest)],check=True,capture_output=True)
 return str(dest.with_suffix('.png'))
for p in pages:
 reader=pypdf.PdfReader(ROOT/f'01_sources/papers/{p}.pdf')
 (ROOT/f'02_extractions/{p}_reading.txt').write_text('\n\n'.join(f'=== PDF PAGE {i+1} ===\n'+page.extract_text() for i,page in enumerate(reader.pages)),encoding='utf-8')
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool: rendered=list(pool.map(render,[(p,n) for p,ns in pages.items() for n in ns]))
from PIL import Image,ImageDraw
for ident in pages:
 paths=sorted(out.glob(f'{ident}_page*.png'))
 ims=[Image.open(path).convert('RGB') for path in paths]
 canvas=Image.new('RGB',(sum(im.width for im in ims),max(im.height for im in ims)+30),'white');x=0
 for path,im in zip(paths,ims):
  canvas.paste(im,(x,30));ImageDraw.Draw(canvas).text((x+10,8),path.name,fill='black');x+=im.width
 canvas.save(out/f'{ident}_selected_pages.png')
(ROOT/'07_logs/part_18_pdf_review_pipeline.json').write_text(json.dumps({'date':'2026-12-01','pypdf':pypdf.__version__,'fonttools':importlib.metadata.version('fonttools'),'poppler_executable':exe,'rendered_pages':rendered,'reading_scope':'Targeted body, methods, results and selected appendices; not every reference or appendix page read'},indent=2),encoding='utf-8')
print('Extracted six PDFs and rendered twelve selected pages.')
