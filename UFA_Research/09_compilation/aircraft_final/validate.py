"""Rebuild bucket inputs with a second implementation and compare paired binary programmes."""
import ast, csv
from benchmark import D,read,table,mip

def run():
    result=[]
    alfa=read('gap_records.json')['records']
    sead=read('transfer_inputs.json')
    for row in csv.DictReader((D/'audit.csv').open()):
        if row['target']!='middle' or row['bucket']!='3':continue
        i=int(row['file'])
        if row['dataset']=='ALFA':
            x=[int(y>200000000) for y in alfa[i]['post_onset_gap_ns']]
        else:
            x=[int(y) for y in sead[i]['bits']]
        n=len(x);T=(n//4,3*n//4)
        assert sum(x[slice(*T)])==int(row['truth'])
        B=[]
        for j in range(0,n,4):
            b=x[j:j+8]
            allowed=[u for u in range(len(b)+1) if u//3==sum(b)//3]
            B.append((j,j+len(b),min(allowed),max(allowed)))
        for method in ('opt','geometry'):
            q=ast.literal_eval(row[method+'_window'])
            v=mip(n,B,T,q,0)
            assert v==int(row[method])
            result.append(dict(dataset=row['dataset'],file=i,method=method,window=q,width=v))
    assert len(result)==288
    table('binary_checks.csv',result)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Run without -O')
    run()
