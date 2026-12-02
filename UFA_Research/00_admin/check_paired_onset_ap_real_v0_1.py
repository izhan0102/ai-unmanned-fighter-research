"""Independent full real enumeration via sorted-label cumulative sums, not polynomials."""
from pathlib import Path
from fractions import Fraction
from itertools import product
from collections import defaultdict
from time import perf_counter
import csv,gzip,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/annotation_replay_deps'))
import numpy as np

def exact_ap(scores,y):
    blocks={}
    for s,v in zip(scores,y):
        r,p=blocks.get(s,(0,0));blocks[s]=(r+1,p+int(v))
    rank=positives=0;value=Fraction()
    for s in sorted(blocks,reverse=True):
        r,p=blocks[s];rank+=r;positives+=p;value+=Fraction(p*positives,rank)
    return value/sum(map(int,y))

def main():
    source=ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1';out=ROOT/'06_experiments/results/paired_onset_ap_v0_1'
    with gzip.open(source/'score_inputs.csv.gz','rt',encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    sessions=defaultdict(list)
    for r in rows:sessions[r['session']].append(r)
    bands=json.loads((source/'allowed_bands.json').read_text());details=json.loads((out/'details.json').read_text());total=checks=0;start=perf_counter();records=[]
    for record in details:
        rr=sessions[record['session']];groups=[g['session_local_indices'] for g in next(x for x in bands if x['session']==record['session'])['groups']]
        fixed=np.array([int(r['source_label']) for r in rr],dtype=np.int64)
        for g in groups:fixed[g]=0
        scores=[np.array([float(r[k]) for r in rr]) for k in ('U_score','W_score')];layouts=[]
        for s in scores:
            order=np.argsort(-s,kind='stable');ss=s[order];ends=np.r_[np.flatnonzero(ss[:-1]!=ss[1:]),len(ss)-1];layouts.append((order,ends))
        minima=np.full(3,np.inf);maxima=np.full(3,-np.inf)
        for counts in product(*(range(len(g)+1) for g in groups)):
            y=fixed.copy()
            for g,k in zip(groups,counts):
                if k:y[g[-k:]]=1
            aps=[]
            for order,ends in layouts:
                cum=np.cumsum(y[order])[ends];block=np.diff(np.r_[0,cum]);aps.append(float(np.sum(block*cum/(ends+1))/y.sum()))
            vals=np.array([aps[0],aps[1],aps[0]-aps[1]]);minima=np.minimum(minima,vals);maxima=np.maximum(maxima,vals);total+=1
        for index,mode in enumerate(('a','b','difference')):
            b=record['bounds'][mode]
            assert abs(minima[index]-b['lower'])<2e-12
            assert abs(maxima[index]-b['upper'])<2e-12
            for edge in ('lower','upper'):
                y=fixed.copy()
                for g,k in zip(groups,b[edge+'_suffix_counts']):
                    if k:y[g[-k:]]=1
                ap=[exact_ap(s,y) for s in scores];v={'a':ap[0],'b':ap[1],'difference':ap[0]-ap[1]}[mode]
                assert v==Fraction(b[edge+'_exact']);checks+=1
        records.append({'session':record['session'],'independent_lower':minima.tolist(),'independent_upper':maxima.tolist()})
    result={'passed':True,'full_real_assignments':total,'exact_rational_endpoint_checks':checks,'seconds':perf_counter()-start,'exhaustive_check_arithmetic':'Independent direct tie-block AP in float64, tolerance 2e-12; endpoint witnesses independently exact rational. Solver uses exact integer enumeration.','same_personnel':True,'records':records}
    (ROOT/'07_logs/part_78_ap_real_checks.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k!='records'}))
if __name__=='__main__':main()
