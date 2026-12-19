"""Create a blinded coding sheet or compare a completed sheet. No scores are pre-filled."""
from pathlib import Path
from collections import Counter
import csv,json,sys
d=Path(__file__).resolve().parent
fields=['U','F','A','H','T','E']
def metric(pairs):
    n=len(pairs)
    if not n:return dict(n=0,agreement_percent=None,kappa=None)
    a,b=map(Counter,zip(*pairs))
    hits=sum(x==y for x,y in pairs)
    chance=sum(a[k]*b[k] for k in (0,1))
    return dict(n=n,agreement_percent=100*hits/n,kappa=(n*hits-chance)/(n*n-chance) if chance<n*n else None)
def main():
    src=json.loads((d/'reports.json').read_text(encoding='utf-8-sig'))
    if len(sys.argv)==1:
        with (d/'blank_review.csv').open('x',encoding='utf8',newline='') as f:
            w=csv.writer(f,lineterminator='\n')
            w.writerow(['id','url']+fields+['locator_and_reason'])
            for r in src:w.writerow([r['id'],r['url']]+['']*7)
        return
    with open(sys.argv[1],encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    lookup={r['id']:r for r in rows}
    if len(rows)!=len(src) or set(lookup)!={r['id'] for r in src}:raise ValueError('IDs must appear exactly once')
    pairs={k:[] for k in fields}
    notes=[]
    for x in src:
        y=lookup[x['id']]
        if x['url']!=y['url'] or not y['locator_and_reason'].strip():raise ValueError('Check URL and reason for '+x['id'])
        for k,v in zip(fields,['uncrewed','automation','ai','oversight','test_minutes','active_minutes']):
            if y[k] not in ('0','1','NA'):raise ValueError('Incomplete or invalid judgement')
            a=int(x[v] is not None) if k in ('T','E') else x[v]
            if y[k]!='NA':pairs[k].append((a,int(y[k])))
            if str(a)!=y[k]:notes.append([x['id'],k,a,y[k],x['basis'],y['locator_and_reason']])
    print(json.dumps(dict(per_field={k:metric(v) for k,v in pairs.items()},disagreements_or_missing=notes),indent=2))
if __name__=='__main__':main()
