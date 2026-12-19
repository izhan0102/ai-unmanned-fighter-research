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
fig,axes=plt.subplots(2,1,figsize=(6.25,4.6))
for ax,data,title in zip(axes,[read('benchmark.json')['archive']['0']['mean'],read('transfer.json')['error_zero']['mean']],['ALFA   /   37 files','UAV-SEAD   /   107 files']):
    vals=[data[k] for k in ['prior','uniform','widest','overlap','first' if 'first' in data else 'opt']]
    ax.barh(range(5),vals,color=[grey,grey,grey,navy,teal],height=.7)
    for i,x in enumerate(vals):ax.text(x+.02*max(vals),i,f'{x:.2f}',va='center',fontsize=10)
    ax.set_yticks(range(5),['No request','Uniform','Widest','Overlap','Minimax'])
    ax.invert_yaxis()
    ax.set_xlim(0,max(vals)*1.2)
    ax.set_title(title,loc='left',weight='bold',color=navy,fontsize=11)
axes[1].set_xlabel('Mean worst-case width (counts, lower is better)')
save('widths')
fig,ax=plt.subplots(figsize=(6.25,3.3))
a=rows('files.csv')[::2];b=rows('transfer.csv')[::2]
for k,(v,l) in enumerate([(a,'ALFA'),(b,'UAV-SEAD')]):
    z=[int(r['overlap'])-int(r['opt' if k==0 else 'first']) for r in v]
    print(l,dict((i,z.count(i)) for i in set(z)))
    w=np.arange(max(z)+1)
    bars=ax.bar(w+(k-.5)*.36,[z.count(i) for i in w],width=.34,color=[teal,navy][k],label=l)
    ax.bar_label(bars,labels=[str(z.count(i)) if z.count(i) else '' for i in w],padding=3)
ax.set_ylim(0,80)
ax.legend(frameon=False)
ax.set_ylabel('Number of files')
ax.set_xlabel('Worst-case width saved versus overlap (counts)')
ax.set_xticks(range(max(int(r['overlap'])-int(r['opt' if 'opt' in r else 'first']) for r in a+b)+1))
save('wins')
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
