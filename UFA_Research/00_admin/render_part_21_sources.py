from pathlib import Path
import subprocess,shutil,json
root=Path('UFA_Research');out=root/'02_extractions/part_21_review_pages';out.mkdir(exist_ok=True)
pages={'P24':[1,2,3,4],'P25':[3,4],'P26':[2,3],'P27':[7,8]}
for p,ns in pages.items():
 for n in ns:subprocess.run([shutil.which('pdftoppm'),'-f',str(n),'-l',str(n),'-singlefile','-scale-to','1600','-png',str(root/f'01_sources/papers/{p}.pdf'),str(out/f'{p}_page_{n:02}')],check=True,capture_output=True)
(root/'07_logs/part_21_render_scope.json').write_text(json.dumps({'pages':pages,'note':'P24 is scanned; pypdf extraction is blank; read selected renders instead'},indent=2),encoding='utf-8')
print('Rendered ten selected pages.')
