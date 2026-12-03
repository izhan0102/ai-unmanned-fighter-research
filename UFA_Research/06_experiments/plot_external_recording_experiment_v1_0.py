"""Plot saved external results only; no fitting or result-based model selection."""
from pathlib import Path
import json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
O=ROOT/'06_experiments/results/external_recording_experiment_v1_0'
F=ROOT/'05_figures/external_recording_experiment_v1_0'

def main():
    F.mkdir(parents=True,exist_ok=True)
    metrics=json.loads((O/'fold_metrics.json').read_text());result=json.loads((O/'result.json').read_text());deletions=json.loads((O/'group_deletion_views.json').read_text())
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'svg.fonttype':'none'})
    fig,(left,right)=plt.subplots(1,2,figsize=(12.8,5.4),gridspec_kw={'width_ratios':[1,1.3]})
    colors={'Q':'#286f9b','U':'#cb6334','W':'#3c8761'}
    labels={'Q':'Q: labelled only','U':'U: add unannotated as normal','W':'W: match negative class mass'}
    for arm,offset in [('Q',-.22),('U',0),('W',.22)]:
        values=[100*next(r['ap'] for r in metrics if r['fold']==f and r['arm']==arm) for f in range(3)]
        left.bar([f+offset for f in range(3)],values,width=.2,color=colors[arm],label=labels[arm])
    for f in range(3):
        prevalence=next(r['constant_score_ap'] for r in metrics if r['fold']==f)
        left.plot([f-.35,f+.35],[100*prevalence]*2,color='#555555',linestyle=':',linewidth=1.3)
    left.set(xticks=[0,1,2],xticklabels=['Fold 0\n15 N / 8 A','Fold 1\n15 N / 8 A','Fold 2\n13 N / 5 A'],ylim=(0,100),ylabel='Average precision (%)',title='A  Held-out recording rankings')
    left.legend(loc='upper right',fontsize=8,frameon=False)
    fig.text(.07,.065,'N: Normal; A: named anomaly. Dotted segments show constant-score AP.',fontsize=8,color='#555555')
    values=[100*r['ap_U_minus_W'] for r in result['fold_differences']]
    right.scatter(values,[4,3,2],s=55,color=colors['U'],zorder=3)
    right.scatter([100*result['primary_endpoint']],[1],marker='D',s=60,color='#222222',zorder=3)
    views=[r['mean_ap_U_minus_W']*100 for r in deletions if r['defined']]
    jitter=[-.14+.28*i/max(len(views)-1,1) for i in range(len(views))]
    right.scatter(views,jitter,s=19,alpha=.6,color='#7865a6',edgecolors='none')
    right.axvline(0,color='#666666',linewidth=1,linestyle='--')
    right.set(yticks=[4,3,2,1,0],yticklabels=['Fold 0','Fold 1','Fold 2','Equal-fold mean','49 group-deletion\nviews (dependent)'],ylim=(-.55,4.65),xlabel='AP(U) minus AP(W), percentage points',title='B  Direction and declared group sensitivity')
    right.set_xlim(min(values+views)-1,1)
    for value,y in zip(values+[100*result['primary_endpoint']],[4,3,2,1],strict=True):right.annotate(f'{value:+.2f}',(value,y),xytext=(5,7),textcoords='offset points',fontsize=9)
    right.grid(axis='x',alpha=.18);right.text(.02,.015,'Deletion views are not confidence intervals.',transform=right.transAxes,fontsize=8,color='#555555')
    fig.suptitle('Frozen external recording experiment: adding assumed-normal data lowers AP',fontsize=13,x=.51,y=.99)
    fig.text(.5,.91,'64 labelled + 43 unannotated recordings admitted; 9 fixed ridge fits; no replacements or tuning',ha='center',fontsize=10)
    fig.subplots_adjust(left=.07,right=.985,bottom=.19,top=.81,wspace=.56)
    for extension in ('png','svg'):fig.savefig(F/f'external_recording_results.{extension}',dpi=180,facecolor='white')
    plt.close(fig)
    (F/'caption.md').write_text('External UAV-SEAD recording-level experiment, frozen protocol v1.0. Q uses labelled training only; U adds entirely unannotated training recordings as assumed negatives; W matches U negative training mass using labelled records. Panel A gives held-out AP; dotted marks are prevalence references. Panel B gives U minus W AP differences and all 49 prespecified group-deletion means, without refitting. Three deletion groups have no admitted labelled recordings and reproduce the baseline mean; the remaining 46 are nonempty deletion views. Views are dependent, not independent samples or confidence intervals. All three fold AP differences and all deletion means are negative. This describes the curated source-annotated cohort, not physical fault truth, deployment utility or a population effect.\n',encoding='utf-8')
    print(F/'external_recording_results.png')

if __name__=='__main__':main()
