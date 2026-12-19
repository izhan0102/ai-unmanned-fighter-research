from benchmark import read,write,table,menu,dense,sweep,count,after,prepare,score,accumulate,statistics
from followup import check_witness
def run():
    rows=[];n=127;T=s,t=(n//4,3*n//4)
    Q=menu(n,T)
    def overlap(q):return max(0,min(q[1],t)-max(q[0],s))
    ov=min(Q,key=lambda q:(-overlap(q),q[1]-q[0]-overlap(q)))
    for ix,obj in enumerate(read('transfer_inputs.json')):
        x=list(map(int,obj['bits']))
        assert len(x)==n and set(x)<={0,1}
        p=list(accumulate(x,initial=0));B=[]
        for i in range(0,n,4):
            j=min(i+8,n);v=p[j]-p[i]
            B.append((i,j,max(v-1,0),min(j-i,v+1)))
        d=dense(n,B)
        ws,wt=prepare(n,B,s,t)
        wide=max(Q,key=lambda q:d[q[0]][q[1]]+d[q[1]][q[0]])
        for e in [0,1]:
            vals={q:score(ws,wt,t,*q,e) for q in Q}
            obs={q:after(d,T,q,count(p,q),e) for q in Q}
            for q in Q:
                assert vals[q]==sweep(d,T,q,e)
                assert 0<=obs[q]<=vals[q]<=ws[t]
            old=min(Q,key=vals.get)
            if e==0:chosen=old
            assert vals[old]==vals[chosen]
            check_witness(n,B,T,chosen,e,vals[chosen])
            row=dict(file=ix,error=e,truth=count(p,T),prior=ws[t],changed=int(old!=chosen))
            for label,q in dict(first=chosen,old=old,overlap=ov,widest=wide).items():
                row[label+'_window']=str(q);row[label]=vals[q];row[label+'_obs']=obs[q]
            row.update(uniform=statistics.mean(vals.values()),uniform_obs=statistics.mean(obs.values()))
            rows.append(row)
    assert len(rows)==214
    table('transfer.csv',rows)
    def stats(z):
        if not z:return dict(n=0)
        diff=[r['first_obs']-r['old_obs'] for r in z]
        return dict(n=len(z),mean={k:statistics.mean(r[k] for r in z) for k in z[0] if k not in ['file','error','truth','changed'] and not k.endswith('window')},
          difference=statistics.mean(diff),better=sum(x<0 for x in diff),tie=diff.count(0),worse=sum(x>0 for x in diff),
          strict_against_overlap=sum(r['first']<r['overlap'] for r in z),loss_obs_overlap=sum(r['first_obs']>r['overlap_obs'] for r in z))
    result={'scores':len(rows)*len(Q),'error_zero':stats(rows[::2]),'error_one':stats(rows[1::2]),'changed_only':stats([r for r in rows if r['changed']])}
    write('transfer.json',result);print(result)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Enable assertions')
    run()
