"""Post hoc evaluation-weight sensitivity. Run with Python 3.10+ in the archive."""
from fractions import Fraction as F
from pathlib import Path
import json, hashlib
here=Path(__file__).resolve().parent
src=here.parents[1]/'06_experiments/results'
out={'inputs':{},'metrics':{},'fits':0}
def read(name):
    data=(src/name).read_bytes()
    out['inputs'][name]=hashlib.sha256(data).hexdigest()
    return json.loads(data)
ap=read('paired_onset_ap_v0_1/details.json')
auc=read('paired_onset_auc_bounds_v0_1/session_bound_details.json')
sessions=[v['session'] for v in ap]
assert sessions==[v['session'] for v in auc] and len(set(sessions))==12
assert sum(v['n'] for v in auc)==47111
p=F(1,12)
def endpoints(metric,side):
    return [F((v['bounds']['difference'] if metric=='AP' else v['paired'])[side+'_exact'])
            for v in (ap if metric=='AP' else auc)]
def dot(w,d):
    return sum(a*b for a,b in zip(w,d,strict=True))
def interval(w,m):
    return [float(100*dot(w,endpoints(m,s))) for s in ['lower','upper']]
def shift(a,b,t):
    w=[p]*12
    w[a]-=t
    w[b]+=t
    assert min(w)>=0 and sum(w)==1 and sum(abs(x-p) for x in w)==2*t
    return w
for m,sign in [('AP',1),('AUC',-1)]:
    rec=out['metrics'][m]={}
    rec['equal_pp']=interval([p]*12,m)
    rec['row_weighted_session_pp']=interval([F(v['n'],47111) for v in auc],m)
    for side in ['lower','upper']:
        d=[sign*x for x in endpoints(m,side)]
        a,b=d.index(max(d)),d.index(min(d))
        t=p*sum(d)/(d[a]-d[b])
        assert 0<t<p and dot(shift(a,b,t),d)==0
        # Independent check by solving each directed edge's affine zero.
        edges=[p*sum(d)/(x-y) for x in d for y in d if x>y]
        assert min(edges)==t
        rec[side]={'from':sessions[a],'to':sessions[b],'tv_percent':float(t*100),
                   'ratio':str(t),'candidate_edges':len(edges)}
    assert rec['lower']['from']==rec['upper']['from'] and rec['lower']['to']==rec['upper']['to']
    w=shift(a,b,F(1,20))
    rec['example_5_percent']={k:interval(w,k) for k in ['AP','AUC']}
    assert all(sign*x<0 for v in rec['example_5_percent'].values() for x in v)
out['sessions']=[dict(id=v,rows=auc[i]['n'],**{k:interval([int(i==j) for j in range(12)],k)
                for k in ['AP','AUC']}) for i,v in enumerate(sessions)]
(here/'sensitivity.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf8')
for m,v in out['metrics'].items():
    for k,z in v.items():
        print(m,k,z['tv_percent'] if k in ('lower','upper') else z)
