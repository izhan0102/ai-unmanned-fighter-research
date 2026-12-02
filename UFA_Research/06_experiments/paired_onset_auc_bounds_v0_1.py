"""Exact finite-label AUC bounds with ordered, disjoint ambiguous onset bands."""
from fractions import Fraction
def doubled_ranks(scores):
    order=sorted(range(len(scores)),key=lambda i:scores[i]);out=[0]*len(scores);start=0
    while start<len(order):
        end=start+1
        while end<len(order) and scores[order[end]]==scores[order[start]]:end+=1
        for j in range(start,end):out[order[j]]=start+1+end
        start=end
    return out
def bounds(scores_a,scores_b,fixed_labels,groups,mode='difference'):
    n=len(fixed_labels)
    if len(scores_a)!=n or len(scores_b)!=n or not all(y in (0,1) for y in fixed_labels):raise ValueError('Invalid aligned inputs')
    uncertain=[i for g in groups for i in g]
    if len(set(uncertain))!=len(uncertain) or any(i<0 or i>=n or fixed_labels[i]!=0 for i in uncertain):raise ValueError('Bands must be disjoint in-range indices with zero baseline')
    ra=doubled_ranks(scores_a);rb=doubled_ranks(scores_b)
    coeff=[a-b for a,b in zip(ra,rb)] if mode=='difference' else ra if mode=='a' else rb if mode=='b' else None
    if coeff is None:raise ValueError('Unknown bound mode')
    p0=sum(fixed_labels);base=sum(y*c for y,c in zip(fixed_labels,coeff))
    if p0==0 or p0+len(uncertain)==n:raise ValueError('Feasible single-class labels: AUC is not defined for the whole contract')
    # State: added positive count -> (minimum linear contribution, choices, maximum, choices).
    dp={0:(0,(),0,())};transitions=0
    for group in groups:
        options=[(k,sum(coeff[i] for i in group[len(group)-k:])) for k in range(len(group)+1)]
        nxt={}
        for prev,(lo,lop,hi,hip) in dp.items():
            for k,value in options:
                transitions+=1;count=prev+k;newlo=lo+value;newhi=hi+value
                if count not in nxt:nxt[count]=(newlo,lop+(k,),newhi,hip+(k,))
                else:
                    old=nxt[count];nxt[count]=(newlo,lop+(k,),old[2],old[3]) if newlo<old[0] else old;old=nxt[count]
                    if newhi>old[2]:nxt[count]=(old[0],old[1],newhi,hip+(k,))
        dp=nxt
    lower=upper=None;lower_choices=upper_choices=None;states=[]
    for k,(lo,lop,hi,hip) in sorted(dp.items()):
        p=p0+k;offset=0 if mode=='difference' else p*(p+1);den=2*p*(n-p)
        a=Fraction(base+lo-offset,den);b=Fraction(base+hi-offset,den)
        states.append({'uncertain_positives':k,'minimum_linear_contribution':lo,'maximum_linear_contribution':hi,'lower_exact':str(a),'upper_exact':str(b)})
        if lower is None or a<lower:lower=a;lower_choices=lop
        if upper is None or b>upper:upper=b;upper_choices=hip
    return {'lower':float(lower),'upper':float(upper),'lower_exact':str(lower),'upper_exact':str(upper),'lower_suffix_counts':list(lower_choices),'upper_suffix_counts':list(upper_choices),'positive_count_range':[p0,p0+len(uncertain)],'uncertain_rows':len(uncertain),'groups':len(groups),'reachable_count_states':len(dp),'dp_transitions':transitions,'states':states}
def witness(fixed,groups,counts):
    y=list(fixed)
    for group,k in zip(groups,counts,strict=True):
        if not 0<=k<=len(group):raise ValueError('Bad suffix count')
        for i in group[len(group)-k:]:y[i]=1
    return y
