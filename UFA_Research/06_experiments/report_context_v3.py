"""Plot finite construction results and failure repair from archived decisions."""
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
    source=ROOT/'06_experiments/results/context_v3/summary.json'
    summary=json.loads(source.read_text(encoding='utf-8'))
    out=ROOT/'05_figures/context_v3';out.mkdir(exist_ok=True)
    methods=['span_evidence','frozen_v2_4','context_v3','abstain_all']
    labels=['Literal evidence','Frozen v2.4','Context repair v3','Abstain all']
    values=summary['labelled_candidate_methods']
    fig,axes=plt.subplots(1,2,figsize=(11.5,4.7),gridspec_kw={'width_ratios':[1.35,1]})
    good=[values[m]['correct_accepted'] for m in methods];wrong=[values[m]['incorrect_accepted'] for m in methods]
    axes[0].barh(labels,good,color='#267968',label='Correct accepted')
    axes[0].barh(labels,wrong,left=good,color='#b84c47',label='Incorrect accepted')
    for i,(g,b) in enumerate(zip(good,wrong)):axes[0].text(g+b+8,i,f'{g} correct / {b} wrong',va='center',fontsize=8)
    axes[0].invert_yaxis();axes[0].set_xlim(0,720);axes[0].set_xlabel('Supplied candidate count')
    axes[0].set_title('264 labelled inputs; 1,392 authored candidates',fontsize=10)
    axes[0].legend(loc='lower right',fontsize=8)
    families=[f for f in summary['by_family'] if summary['by_family'][f]['cases']['reference_agreeing_covered']]
    retained=[summary['by_family'][f]['cases']['reference_agreeing_covered'] for f in families]
    axes[1].barh([f.replace('_',' ') for f in families],retained,color='#267968')
    axes[1].set_xlim(0,27);axes[1].invert_yaxis();axes[1].set_xlabel('Reference-matching input interpretations')
    axes[1].tick_params(axis='y',labelsize=7);axes[1].set_title('Context v3: each labelled construction family',fontsize=10)
    for ax in axes:ax.spines[['top','right']].set_visible(False)
    fig.suptitle('Repair uses explicit context meaning, not literal occurrence alone',fontsize=12)
    fig.text(.5,.015,'Author-constructed finite evaluation; 216 separate boundary inputs unresolved. No population or aircraft guarantee.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.045,1,.94))
    fig.savefig(out/'context_repair.png',dpi=180);fig.savefig(out/'context_repair.svg');plt.close(fig)
    with (out/'plot_data.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=['method']+list(values[methods[0]]));writer.writeheader()
        for method in methods:writer.writerow({'method':method,**values[method]})
    (out/'provenance.json').write_text(json.dumps({'source':str(source.relative_to(ROOT)),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'matplotlib':matplotlib.__version__,
        'inference':False,'limits':'Authored construction candidates; methods are not deployed aircraft systems'},indent=2),encoding='utf-8')
    print('Generated finite repair comparison figure, plotting data and provenance.')


if __name__=='__main__':main()
