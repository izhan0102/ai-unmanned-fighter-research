"""Generate figures from recorded results only; no model execution."""
from pathlib import Path
import csv
import hashlib
import json
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    source=ROOT/'06_experiments/results/span_evidence_v0_1/summary.json'
    summary=json.loads(source.read_text(encoding='utf-8'))
    out=ROOT/'05_figures/span_evidence_v0_1';out.mkdir(exist_ok=True)
    pools={'Authored challenge candidates (N=92)':summary['by_split']['challenge'],
           'Cached 4B outputs, post-hoc spans (N=36)':summary['cached_model_replay']['large']}
    methods=['schema_only','frozen_agreement','span_evidence','combined','abstain_all']
    names=['Schema only','Frozen checker','Span evidence','Both checks','Abstain all']
    fig,axes=plt.subplots(1,2,figsize=(12,4.8))
    data=[]
    for ax,(title,values) in zip(axes,pools.items()):
        good=[values[m]['correct_accepted'] for m in methods]
        wrong=[values[m]['incorrect_accepted'] for m in methods]
        ax.barh(names,good,color='#247c68',label='Correct accepted')
        ax.barh(names,wrong,left=good,color='#bd4b45',label='Incorrect accepted')
        for i,(g,b) in enumerate(zip(good,wrong)):
            ax.text(g+b+0.5,i,f'{g} correct / {b} incorrect',va='center',fontsize=8)
        ax.set_xlim(0,max(g+b for g,b in zip(good,wrong))*1.42+3)
        ax.invert_yaxis();ax.set_xlabel('Candidate/output count');ax.set_title(title,fontsize=10)
        ax.spines[['top','right']].set_visible(False)
        for method in methods:data.append({'pool':title,'method':method,**values[method]})
    axes[0].legend(loc='lower right',fontsize=8)
    fig.suptitle('Literal evidence and arithmetic do not establish sentence meaning',fontsize=13)
    fig.text(.5,.015,'Different pools shown separately. Authored challenges share authorship; cached outputs remain development data.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.045,1,.94))
    fig.savefig(out/'acceptance_counts.png',dpi=180);fig.savefig(out/'acceptance_counts.svg');plt.close(fig)
    with (out/'plot_data.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    (out/'provenance.json').write_text(json.dumps({'source':str(source.relative_to(ROOT)),
        'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'matplotlib':matplotlib.__version__,
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'new_model_inference':False},indent=2),encoding='utf-8')
    print('Generated PNG, SVG, plotting data and provenance from measured decisions.')


if __name__=='__main__':main()
