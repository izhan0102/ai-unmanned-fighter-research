"""Sorting baseline for exact shared-label AUC bounds without temporal order."""
from fractions import Fraction
from paired_onset_auc_bounds_v0_1 import doubled_ranks
def bounds(scores_a,scores_b,fixed,uncertain):
    n=len(fixed);require=set(uncertain)
    if len(require)!=len(uncertain) or any(i<0 or i>=n or fixed[i]!=0 for i in uncertain):raise ValueError('Invalid uncertainty indices')
    ra=doubled_ranks(scores_a);rb=doubled_ranks(scores_b);coeff=[a-b for a,b in zip(ra,rb,strict=True)];base=sum(y*c for y,c in zip(fixed,coeff,strict=True));p0=sum(fixed)
    if p0==0 or p0+len(uncertain)==n:raise ValueError('Undefined AUC is feasible')
    order=sorted(uncertain,key=lambda i:(coeff[i],i));prefix=[0]
    for i in order:prefix.append(prefix[-1]+coeff[i])
    minimum=maximum=None;lo_k=hi_k=None;total=len(order)
    for k in range(total+1):
        p=p0+k;den=2*p*(n-p);lo=Fraction(base+prefix[k],den);hi=Fraction(base+prefix[-1]-prefix[total-k],den)
        if minimum is None or lo<minimum:minimum=lo;lo_k=k
        if maximum is None or hi>maximum:maximum=hi;hi_k=k
    return {'lower_exact':str(minimum),'upper_exact':str(maximum),'lower':float(minimum),'upper':float(maximum),'lower_positive_uncertain_indices':order[:lo_k],'upper_positive_uncertain_indices':order[total-hi_k:] if hi_k else [],'uncertain_rows':total}
