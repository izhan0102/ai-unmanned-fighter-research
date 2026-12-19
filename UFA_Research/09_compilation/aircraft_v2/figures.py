from pathlib import Path
import sys,json
d=Path(__file__).resolve().parent
if len(d.parents)>2:sys.path.insert(0,str(d.parents[2]/'.local_runtime/plotdeps'))
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import numpy as np
def load(f):
    return json.loads((d/f).read_text(encoding='utf-8-sig'))
def save(name):
    plt.tight_layout(pad=.65)
    plt.savefig(d/(name+'.pdf'),metadata={'CreationDate':None})
    plt.savefig(d/(name+'.png'),dpi=220)
    plt.close()
navy,teal,rust,grey='#17344d','#007873','#af4b25','#e7ecf0'
plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'text.color':navy,'axes.labelcolor':navy,'axes.spines.left':False})
r=load('reports.json')
a=load('results.json')
fig,ax=plt.subplots(figsize=(6.6,7.25))
arr=np.array([[int(bool(row[k])) for k in ['uncrewed','automation','ai','oversight','test_minutes','active_minutes']] for row in r])
ax.imshow(arr,cmap=ListedColormap([grey,teal]),aspect='auto')
ax.set_yticks(range(len(r)),[x['id']+'   '+x['platform'] for x in r])
ax.set_xticks(range(6),['No crew','Flight\nfunction','AI','Human\nrole','Test\ntime','Precise\nactive time'],fontsize=9)
ax.xaxis.tick_top()
for i,j in np.ndindex(arr.shape):
    ax.text(j,i,'Yes' if arr[i,j] else ('Approx.' if (i,j)==(17,5) else 'Series' if (i,j)==(19,5) else '–'),color='white' if arr[i,j] else navy,ha='center',va='center',size=9)
ax.set_xticks(np.arange(.5,6),minor=True)
ax.set_yticks(np.arange(.5,len(r)),minor=True)
ax.grid(which='minor',color='white',lw=2)
ax.tick_params(which='both',length=0,pad=5)
save('reports')
fig,ax=plt.subplots(figsize=(6,2.42))
for y,(name,items) in enumerate(load('illustrations.json').items()):
    for i,j,typ in items:
        ax.barh(y,j-i,left=i,height=.58,color=dict(active=teal,inactive=grey,unknown=rust)[typ])
        if typ!='inactive':ax.text((i+j)/2,y,str(j-i),ha='center',va='center',color='white',weight='bold')
ax.set_yticks(range(3),['Short','Long','Partial'])
ax.invert_yaxis()
ax.set_xlim(0,60)
ax.set_xlabel('Elapsed minutes in invented examples')
ax.legend(handles=[Patch(color=c,label=l) for c,l in [(teal,'Active'),(grey,'Inactive'),(rust,'Unknown')]],loc='lower center',bbox_to_anchor=(.5,1),ncol=3,frameon=False)
save('examples')
gs=load('inputs/gap_records.json')['records']
fig,ax=plt.subplots(figsize=(6,2.55))
for f in gs:
    x=np.sort(f['post_onset_gap_ns'])/1e6
    ax.step(np.r_[160,x,550],np.r_[0,100*np.arange(1,len(x)+1)/len(x),100],where='post',lw=.7,color=teal,alpha=.32)
x=np.sort(sum([f['post_onset_gap_ns'] for f in gs],[]))/1e6
ax.step(np.r_[160,x,550],np.r_[0,100*np.arange(1,len(x)+1)/len(x),100],where='post',color=navy,lw=2,label='All gaps pooled')
ax.axvline(200,ls='--',color=rust,lw=1.2)
ax.set_xlabel('Gap between successive status messages (ms)')
ax.set_ylabel('At or below (%)')
ax.set_yticks([0,25,50,75,100])
ax.legend(loc='upper center',frameon=False)
save('gaps')
fig,axes=plt.subplots(2,1,figsize=(6.15,4.95))
for ax,k in zip(axes,['AP','AUC']):
    for j,t in enumerate(['-5','0','5']):
        l,h=a['intervals_pp'][t][k]
        c=teal if l>0 else rust
        ax.plot([l,h],[j,j],color=c,lw=4,marker='|',markersize=11)
    ax.set_xlabel('W favoured     '+k+' difference (pp)     U favoured',fontsize=12)
    ax.axvline(0,ls=':',color=navy,lw=1.3)
    ax.set_yticks(range(3),['−5 pp','Equal','+5 pp'],fontsize=12)
    ax.set_ylim(-.5,2.5)
    ax.margins(x=.15); ax.tick_params(axis="x",labelsize=11)
save('weights')
fig,ax=plt.subplots(figsize=(5.8,2.2))
for y,val in enumerate(a['external_AP_pp']):
    ax.barh(y,val,height=.55,color=rust)
    ax.text(val+.2,y,f'{val:.2f}',ha='left',va='center',color='white',weight='bold',fontsize=9)
ax.set_yticks(range(3),['Fold 0','Fold 1','Fold 2'])
ax.invert_yaxis()
ax.set_xlim(-12,0)
ax.set_xlabel('AP difference (percentage points)')
save('external')
