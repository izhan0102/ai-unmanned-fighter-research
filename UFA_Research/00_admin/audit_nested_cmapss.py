from pathlib import Path
import zipfile,io,json,hashlib
root=Path('UFA_Research');outer=Path('.local_runtime/data_audit/NASA_PCoE_turbofan_dataset_6.zip')
with zipfile.ZipFile(outer) as archive:
 member=next(n for n in archive.namelist() if n.endswith('CMAPSSData.zip'));data=archive.read(member)
with zipfile.ZipFile(io.BytesIO(data)) as inner:
 names=inner.namelist();docs=[]
 for name in names:
  if 'readme' in name.lower() or 'license' in name.lower():
   payload=inner.read(name);target=root/'02_extractions'/('S18_'+Path(name).name);target.write_bytes(payload);docs.append({'name':name,'path':str(target.relative_to(root)),'sha256':hashlib.sha256(payload).hexdigest()})
 log={'outer_member':member,'inner_sha256':hashlib.sha256(data).hexdigest(),'inner_bytes':len(data),'zip_crc_error':inner.testzip(),'members':names,'documents':docs,'training':False,'test_label_values_inspected':False}
(root/'07_logs/part_27_nested_dataset_audit.json').write_text(json.dumps(log,indent=2),encoding='utf-8');print(json.dumps(log,indent=2))
