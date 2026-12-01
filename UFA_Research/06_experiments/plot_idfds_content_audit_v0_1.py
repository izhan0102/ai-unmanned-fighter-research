"""Corrected folder counts and explicitly conditional time-base comparison."""
from pathlib import Path
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


if __name__=='__main__':
    paths=[ROOT/'04_data/idfds_fullpath_provenance_v0_2/summary.json',ROOT/'04_data/idfds_content_audit_v0_1/time_literal_comparisons.csv']
    counts=json.loads(paths[0].read_text());times=list(csv.DictReader(paths[1].open()))
    out=ROOT/'05_figures/idfds_content_audit_v0_1';out.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(12,5))
    bars=axes[0].bar(range(3),[116,4,1],color=['#32748b','#aa6736','#736a91'])
    axes[0].bar_label(bars,padding=3);axes[0].set_ylim(0,130)
    axes[0].set_xticks(range(3),['Top-level, raw\npath present','Top-level, raw\npath absent','Separate\nnested folder'],fontsize=9)
    axes[0].set_ylabel('Exact folder paths');axes[0].set_title('Corrected map: 120 top-level + 1 nested')
    x=list(range(len(times)));w=.34
    axes[1].bar([i-w/2 for i in x],[float(r['topic_step_seconds_if_microseconds']) for r in times],width=w,color='#32748b',label='Topic step IF original unit is microseconds')
    axes[1].bar([i+w/2 for i in x],[float(r['displayed_datetime_step_seconds']) for r in times],width=w,color='#aa6736',label='Step in displayed datetime literal')
    axes[1].set_yscale('log');axes[1].set_ylim(.0001,2)
    axes[1].set_xticks(x,[r['grouped_id'] for r in times]);axes[1].set_xlabel('Selected grouped CSV ID')
    axes[1].set_ylabel('First-step duration in seconds (log scale)');axes[1].set_title('Conditional time-base comparison; not a proven export bug')
    axes[1].legend(fontsize=8,loc='upper center')
    for ax in axes:ax.set_axisbelow(True);ax.grid(axis='y',alpha=.15)
    fig.suptitle('Full-path correction and bounded schema audit',fontsize=13)
    fig.text(.5,.015,'Timestamp export provenance remains unverified. No automatic correction, model performance or aircraft capability is claimed.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.07,1,.94]);fig.savefig(out/'corrected_mapping_and_clock.png',dpi=160);fig.savefig(out/'corrected_mapping_and_clock.svg');plt.close(fig)
    (out/'plot_data.json').write_text(json.dumps(dict(folder_counts=[116,4,1],conditional_time_comparisons=times),indent=2))
    (out/'provenance.json').write_text(json.dumps(dict(inputs={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths},
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2))
    print('Saved corrected counts and conditional time-base figure.')
