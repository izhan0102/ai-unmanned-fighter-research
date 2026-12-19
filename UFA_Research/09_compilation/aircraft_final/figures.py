from pathlib import Path
import csv,sys,json
d=Path(__file__).resolve().parent
if len(d.parents)>2:sys.path.insert(0,str(d.parents[2]/'.local_runtime/plotdeps'))
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import ScalarFormatter
def read(f):return json.loads((d/f).read_text(encoding='utf-8-sig'))
def rows(f):return list(csv.DictReader((d/f).read_text().splitlines()))
def save(name):
    plt.tight_layout(pad=.7)
    plt.savefig(d/(name+'.pdf'),metadata={'CreationDate':None})
    plt.savefig(d/(name+'.png'),dpi=220)
    plt.close()
navy,teal,rust,grey='#152f46','#00746c','#b04622','#dae4ea'
plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'text.color':navy,'axes.labelcolor':navy,'axes.spines.left':False,'font.family':'DejaVu Sans'})
fig,ax=plt.subplots(figsize=(6.35,2.9))
for row,l,h,col,name in [(3,0,8,navy,'Total'),(2,4,8,teal,'Outside'),(1,0,1,rust,'One bin'),(0,0,4,navy,'Target')]:
    for i in range(l,h):ax.barh(row,1,left=i,height=.67,color=col,edgecolor='white',linewidth=1.5)
ax.axvline(4,ls=':',color=navy)
ax.set_yticks(range(4),['Target','One bin','Outside','Total'])
ax.set_xticks(range(9))
ax.set_xlim(-.1,8.1)
ax.set_xlabel('Bin boundary')
ax.text(4.22,1,'Total − Outside = Target',va='center',color=teal,fontsize=11,weight='bold')
save('trap')
fig,ax=plt.subplots(figsize=(6.25,3.45))
t=rows('timing.csv')
for method,label,col,mk in [('sweep','Dense + answers',rust,'o'),('dense','Dense + formula',navy,'s'),('sparse','Four searches',teal,'^')]:
    rec=[r for r in t if r['method']==method]
    ax.plot([int(r['n']) for r in rec],[float(r['median_ms']) for r in rec],marker=mk,color=col,label=label,lw=2)
ax.set_xscale('log',base=2);ax.set_yscale('log')
ax.set_xticks([32,64,128,256,512],['32','64','128','256','512'])
ax.set_yticks([.2,1,5,20,100,400],['0.2','1','5','20','100','400'])
ax.grid(axis='y',alpha=.2)
ax.set_xlabel('Binary bins (log scale)')
ax.set_ylabel('Median time (ms, log scale)')
ax.legend(frameon=False,fontsize=9,loc='upper left')
save('runtime')
