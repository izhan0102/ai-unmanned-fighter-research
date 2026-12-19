"""Separate numerical check using session CSVs and constrained linear programs."""
import csv,json,scipy
import numpy as np
from pathlib import Path
from scipy.optimize import linprog
root=Path(__file__).resolve().parent
r=json.loads((root/'sensitivity.json').read_text())
checks=[]
I=np.eye(12)
p=np.ones(12)/12
for m,path in [('AP','paired_onset_ap_v0_1/sessions.csv'),('AUC','paired_onset_auc_bounds_v0_1/session_bounds.csv')]:
    with (root.parents[1]/'06_experiments/results'/path).open() as stream:
        rows=list(csv.DictReader(stream))
    assert [x['session'] for x in rows]==[x['id'] for x in r['sessions']]
    for side in ['lower','upper']:
        d=np.array([float(x['paired_'+side]) for x in rows])
        v=linprog(np.r_[np.zeros(12),np.ones(12)/2],A_ub=np.block([[I,-I],[-I,-I]]),
          b_ub=np.r_[p,-p], A_eq=np.array([np.r_[np.ones(12),np.zeros(12)],np.r_[d,np.zeros(12)]]),
          b_eq=[1,0],method='highs')
        assert v.success
        target=r['metrics'][m][side]
        assert abs(v.fun*100-target['tv_percent'])<1e-10
        assert rows[np.argmin(v.x[:12])]['session']==target['from']
        assert rows[np.argmax(v.x[:12])]['session']==target['to']
        for policy in ['AP','AUC']:
            case=r['metrics'][policy]
            w=p.copy()
            for j,x in enumerate(rows):
                w[j]+=0.05*((x['session']==case['lower']['to'])-(x['session']==case['lower']['from']))
            assert abs(100*w@d-case['example_5_percent'][m][int(side=='upper')])<1e-10
        checks.append(dict(metric=m,endpoint=side,percent=v.fun*100,weights=v.x[:12].tolist()))
print('Verified',len(checks),'LPs and 8 example endpoints')
(root/'lp_checks.json').write_text(json.dumps(dict(scipy=scipy.__version__,checks=checks),indent=2)+'\n')
