"""Optional local extraction from the pinned UAV-SEAD files in the research checkout."""
from pathlib import Path
import json,hashlib,sys,statistics
d=Path(__file__).resolve().parent
r=d.parents[1]
run=r.parent/'.local_runtime'
sys.path[:0]=[str(run/'annotation_replay_deps'),str(run/'external_qualification_deps')]
import pyulog
ledger=json.loads((r/'04_data/external_recording_execution_v1_0/content_admission.json').read_text())
out=[]
for rec in ledger:
    if not rec['eligible']:continue
    key=rec['identity'].split(':')[1]
    f=run/'external_recording_experiment_v1_0'/(key+'.ulg')
    if hashlib.sha256(f.read_bytes()).hexdigest()!=key:raise ValueError('hash mismatch')
    log=pyulog.ULog(str(f),message_name_filter_list=['sensor_combined'],disable_str_exceptions=False)
    sensor=next(v for v in log.data_list if v.name=='sensor_combined' and v.multi_id==0)
    t=list(map(int,sensor.data['timestamp'][:256]))
    if len(t)!=256 or any(a>=b for a,b in zip(t,t[1:])):raise ValueError('timestamps')
    gaps=[b-a for a,b in zip(t,t[1:])]
    m=statistics.median(gaps[:128])
    out.append(dict(identity=key,group=rec['group'],reference=m,bits=''.join('1' if v>m else '0' for v in gaps[128:])))
if len(set(row['identity'] for row in out))!=len(out) or len(out)!=107:raise ValueError('membership')
(d/'transfer_inputs.json').write_text(json.dumps(out,indent=2)+'\n')
print(len(out),'records')
