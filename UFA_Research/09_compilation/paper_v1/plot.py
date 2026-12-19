from pathlib import Path
import json,sys
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parents[2]/'.local_runtime/plotdeps'))
import matplotlib.pyplot as plt
import numpy as np
s=json.loads((here/'sensitivity.json').read_text())['sessions']
fig,axes=plt.subplots(2,1,figsize=(6.4,4.7),sharex=True)
x=np.linspace(-6,6,241)
for ax,m,c in zip(axes,['AP','AUC'],['#006c77','#844320']):
    d=np.array([r[m] for r in s])
    y=d.mean(axis=0)+x[:,None]/100*(d[2]-d[6])
    ax.axhline(0,color='#313a46',lw=1)
    ax.axvline(0,color='#526070',ls=':',lw=1)
    ax.fill_between(x,y[:,0],y[:,1],color=c,alpha=.35)
    ax.plot(x,y,color=c,lw=1.25)
    t=-100*d.mean(axis=0)/(d[2]-d[6])
    ax.axvspan(min(t),max(t),color=c,alpha=.12)
    ax.text(t.mean(),ax.get_ylim()[1]*.76,('−4.84 to −4.62' if m=='AP' else '3.32 to 3.80'),ha='center',fontsize=10,color=c)
    ax.set_ylabel(m+' difference (pp)',fontsize=11)
    ax.spines[['right','top']].set_visible(False)
    ax.set_xlim(-6,6)
    ax.tick_params(labelsize=10)
axes[1].set_xlabel('Weight moved from September to July (percentage points)',fontsize=11)
fig.tight_layout(pad=.5)
fig.savefig(here/'transfer.png',dpi=330)
fig.savefig(here/'transfer.pdf',metadata={'CreationDate':None})
