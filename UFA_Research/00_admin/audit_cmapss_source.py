from pathlib import Path
import json,urllib.request,hashlib,zipfile
root=Path('UFA_Research');lead=json.loads((root/'07_logs/part_27_dataset_lead.json').read_text());url=lead['matching_links'][0]
local=Path('.local_runtime/data_audit');local.mkdir(exist_ok=True)
p=local/'NASA_PCoE_turbofan_dataset_6.zip'
if not p.exists():
 with urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'Academic data provenance audit'}),timeout=60) as response:p.write_bytes(response.read())
with zipfile.ZipFile(p) as archive:
 names=archive.namelist();documents=[]
 for name in names:
  if 'readme' in name.lower() or 'license' in name.lower():
   data=archive.read(name);target=root/'02_extractions'/('S18_dataset_'+Path(name).name);target.write_bytes(data)
   documents.append({'path':name,'archived_extraction':str(target.relative_to(root)),'sha256':hashlib.sha256(data).hexdigest()})
 log={'date':'2026-12-01','url':url,'local_zip':str(p),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
 'zip_crc_error':archive.testzip(),'members':names,'documentation':documents,'model_training':False,'experiment_performed':False,
 'raw_archive_in_git':False,'reason':'Initial local source audit; documentation and hashes retained; no redistribution assertion'}
(root/'07_logs/part_27_dataset_audit.json').write_text(json.dumps(log,indent=2),encoding='utf-8')
print(json.dumps({'bytes':log['bytes'],'members':names,'documentation':documents},indent=2))
