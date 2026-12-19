"""Rebuild report counts, duration bounds and the illustrative telemetry analyses."""
from pathlib import Path
import json, hashlib, statistics, math
d=Path(__file__).resolve().parent
def read(file):
    return json.loads((d/file).read_text(encoding='utf-8-sig'))
r=read('reports.json')
assert len(set(x['url'] for x in r))==len(r)==9
def counts(rows):
    u,f,a,h,t,e=([x['id'] for x in rows if x[key]] for key in ['uncrewed','automation','ai','oversight','test_minutes','active_minutes'])
    return dict(uncrewed=u,function=f,AI=a,oversight=h,minutes=t,active_minutes=e,
        UF=sorted(set(u)&set(f)),UA=sorted(set(u)&set(a)),UFT=sorted(set(u)&set(f)&set(t)))
s=counts(r)
assert s['UA']==['R5'] and s['UFT']==['R2','R5']
a=dict(report_ids=s,totals={k:len(v) for k,v in s.items()},countries=len(set(x['country'] for x in r)))
a['omit_one_country']={c:counts([x for x in r if x['country']!=c])['UA'] for c in sorted(set(x['country'] for x in r))}
a['test_duration_ceiling_minutes']=sum(x['test_minutes'] for x in r if x['id'] in s['UFT'])
# Two invented example logs. Minutes from start, half-open intervals.
examples=read('illustrations.json')
a['illustrations']={}
for label,log in examples.items():
    totals=[0,0,0]
    for start,stop,state in log:
        assert 0<=start<stop<=60
        totals[['active','inactive','unknown'].index(state)]+=stop-start
    assert sorted(i for start,stop,_ in log for i in range(start,stop))==list(range(60))
    a['illustrations'][label]=[totals[0],totals[0]+totals[2]]
g=read('inputs/gap_records.json')['records']
gs=[v['post_onset_gap_ns'] for v in g]
gaps=sum(gs,[])
frac=[sum(t>200000000 for t in v)/len(v) for v in gs]
assert len(gs)==37 and len(gaps)==2166 and all(frac)
a['timing']=dict(pooled_above=sum(t>200000000 for t in gaps),pooled_n=len(gaps),median_ms=statistics.median(gaps)/1e6,
    equal_file_fraction=statistics.mean(frac),pooled_fraction=sum(t>200000000 for t in gaps)/len(gaps),files=len(gs))
w=read('inputs/sensitivity.json')['sessions']
assert len(w)==12 and sum(v['rows'] for v in w)==47111
a['intervals_pp']={}
for shift in [-5,0,5]:
    wt=[1/12+shift/100*((v['id']=='2018-07-30-16')-(v['id']=='2018-09-11-15')) for v in w]
    assert min(wt)>0 and math.isclose(sum(wt),1)
    a['intervals_pp'][str(shift)]={k:[sum(p*x[k][i] for p,x in zip(wt,w)) for i in [0,1]] for k in ['AP','AUC']}
fm=read('inputs/fold_metrics.json')
a['external_AP_pp']=[100*sum(x['ap']*{'U':1,'Q':0,'W':-1}[x['arm']] for x in fm if x['fold']==i) for i in range(3)]
a['external_mean_pp']=statistics.mean(a['external_AP_pp'])
assert all(x<0 for x in a['external_AP_pp'])
a['sha256']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [d/'reports.json',d/'illustrations.json',*sorted((d/'inputs').glob('*.json'))]}
(d/'results.json').write_text(json.dumps(a,indent=2)+'\n',encoding='utf8')
print(a['totals'],a['timing'],a['illustrations'],a['external_mean_pp'])
