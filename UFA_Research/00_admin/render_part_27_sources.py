from pathlib import Path
import shutil,subprocess,json
root=Path('UFA_Research');out=root/'02_extractions/part_27_review_pages';out.mkdir(exist_ok=True)
for ident,nums in [('P28',[2,24]),('P29',[1,14])]:
 for n in nums:subprocess.run([shutil.which('pdftoppm'),'-f',str(n),'-l',str(n),'-singlefile','-scale-to','1500','-png',str(root/f'01_sources/papers/{ident}.pdf'),str(out/f'{ident}_page_{n:02}')],check=True,capture_output=True)
(root/'07_logs/part_27_reading_scope.json').write_text(json.dumps({'P28':{'targeted_text_pages':[1,2,3,23,24],'visual_pages':[2,24],'limit':'Pages 3 and 23 selectively inspected for context; full methods not reviewed or reproduced'},'P29':{'text':'Text skim across 16 slides; title and continuing-work slides substantively reviewed','visual_pages':[1,14],'limit':'No numerical model reconstruction or controller implementation'}},indent=2),encoding='utf-8')
print('Rendered four source pages; targeted review scope recorded.')
