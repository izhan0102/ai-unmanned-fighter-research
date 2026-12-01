"""Descriptive filename metadata plot, not model-performance evidence."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


if __name__=='__main__':
    source=ROOT/'04_data/idfds_filename_provenance_v0_1/summary.json'
    s=json.loads(source.read_text());out=ROOT/'05_figures/idfds_filename_provenance_v0_1';out.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(11,5))
    labels=['One named source,\nraw path present','Two named\nsources','One named source,\nraw path absent']
    counts=[115,1,4]
    bars=axes[0].bar(range(3),counts,color=['#35758b','#b45b32','#8e6d35'])
    axes[0].bar_label(bars,padding=3);axes[0].set_xticks(range(3),labels,fontsize=9);axes[0].set_ylim(0,128)
    axes[0].set_ylabel('Processed lap folders');axes[0].set_title('All 120 folders: filename evidence')
    sizes=s['candidate_component_sizes'];bars=axes[1].bar(range(len(sizes)),list(sizes.values()),color='#35758b')
    axes[1].bar_label(bars,padding=3,fontsize=8);axes[1].set_xticks(range(len(sizes)),list(sizes),rotation=60,fontsize=8)
    axes[1].set_ylim(0,20);axes[1].set_ylabel('Lap folders in candidate block')
    axes[1].set_title('Graph blocks retain every source association')
    for ax in axes:ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    fig.suptitle('IDF_DS release provenance: naming relations, not proven independent flights',fontsize=12)
    fig.text(.5,.015,'Lap 32 links two source names; laps 117–120 name an absent raw path. No telemetry accuracy or flight capability evaluated.',ha='center',fontsize=8)
    fig.tight_layout(rect=[0,.065,1,.94]);fig.savefig(out/'filename_mapping.png',dpi=160);fig.savefig(out/'filename_mapping.svg');plt.close(fig)
    (out/'plot_data.json').write_text(json.dumps(dict(status_counts=s['status_counts'],candidate_component_sizes=sizes),indent=2))
    (out/'provenance.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2))
    print('Saved descriptive provenance figure and numeric data.')
