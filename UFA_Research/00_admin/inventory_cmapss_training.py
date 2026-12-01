from pathlib import Path
from collections import defaultdict
import io,zipfile,json,hashlib,csv
root=Path('UFA_Research');outer=Path('.local_runtime/data_audit/NASA_PCoE_turbofan_dataset_6.zip')
with zipfile.ZipFile(outer) as z:data=z.read(next(n for n in z.namelist() if n.endswith('CMAPSSData.zip')))
summary={};lifetimes=[]
with zipfile.ZipFile(io.BytesIO(data)) as z:
 for subset in ['FD001','FD002','FD003','FD004']:
  name=f'train_{subset}.txt';payload=z.read(name);lengths=defaultdict(list);mins=None;maxs=None;count=0
  for line in payload.decode('ascii').splitlines():
   values=[float(x) for x in line.split()];assert len(values)==26
   unit,cycle=values[:2];assert unit.is_integer() and cycle.is_integer()
   lengths[int(unit)].append(int(cycle));count+=1
   if mins is None:mins=values[2:];maxs=values[2:]
   else:mins=[min(a,b) for a,b in zip(mins,values[2:])];maxs=[max(a,b) for a,b in zip(maxs,values[2:])]
  assert all(cycles==list(range(1,len(cycles)+1)) for cycles in lengths.values())
  summary[subset]={'member':name,'sha256':hashlib.sha256(payload).hexdigest(),'rows':count,'columns':26,
   'engine_units':len(lengths),'cycle_sequences_start_at_one_and_contiguous':True,
   'sensor_columns_by_count':21,'minimum_training_run_cycles':min(map(len,lengths.values())),
   'maximum_training_run_cycles':max(map(len,lengths.values())),'constant_sensor_indices_1_based':[i+1 for i,(a,b) in enumerate(zip(mins[3:],maxs[3:])) if a==b]}
  lifetimes += [{'subset':subset,'unit':unit,'observed_training_run_cycles':len(cycles)} for unit,cycles in lengths.items()]
out=root/'04_data/cmapss_source_audit';out.mkdir(exist_ok=True)
(out/'training_inventory.json').write_text(json.dumps({'scope':'Descriptive source audit of simulated training data only; no estimator fit or predictive result',
 'outer_zip_sha256':hashlib.sha256(outer.read_bytes()).hexdigest(),'subsets':summary,'test_data_values_analysed':False,'test_RUL_values_inspected':False,
 'readme_numbering_note':'README says 26 columns but final example calls last field sensor 26; five non-sensor columns imply 21 sensor columns; observed width checked rather than blindly copied'},indent=2),encoding='utf-8')
with (out/'training_run_lengths.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.DictWriter(f,fieldnames=list(lifetimes[0]));w.writeheader();w.writerows(lifetimes)
print(json.dumps(summary,indent=2))
