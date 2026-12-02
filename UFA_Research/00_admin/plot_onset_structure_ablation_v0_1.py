"""Correctly separate the effect of pairing from the effect of temporal ordering."""
from pathlib import Path
import sys,json,hashlib,csv
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
    a=ROOT/'06_experiments/results/onset_structure_ablation_v0_1/result.json';b=ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1/result.json';r=json.loads(a.read_text());old=json.loads(b.read_text());out=ROOT/'05_figures/onset_structure_ablation_v0_1';out.mkdir(exist_ok=True)
    data=[('Separate marginal subtraction',old['independent_marginal_subtraction_macro_interval'],'#999999'),('Paired, no temporal order',r['unordered_paired_macro_interval'],'#ee7733'),('Paired, ordered onset bands',r['ordered_paired_macro_interval'],'#4477aa')]
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,4.7),gridspec_kw={'width_ratios':[1.2,1]})
    for j,(label,interval,color) in enumerate(data):ax.plot([100*v for v in interval],[j,j],color=color,lw=6)
    ax.set_yticks(range(3),[d[0] for d in data]);ax.invert_yaxis();ax.set_ylim(2.6,-.6);ax.axvline(0,color='black',lw=.8);ax.set_xlabel('Macro AUC(U) − AUC(W), percentage points');ax.set_title('Most tightening comes from shared labels')
    for j,(label,interval,color) in enumerate(data[1:]):bx.plot([100*v for v in interval],[j,j],color=color,lw=6);bx.scatter([100*v for v in interval],[j,j],color=color,s=25)
    bx.set_yticks([0,1],['Unordered paired','Ordered paired']);bx.invert_yaxis();bx.set_ylim(1.6,-.6);bx.set_xlabel('Macro AUC difference, percentage points');bx.set_title('Zoom: temporal-order contribution')
    fig.suptitle(f"Temporal order reduces width by {100*r['relative_width_reduction_from_temporal_constraint']:.3f}% beyond pairing",fontsize=13)
    fig.text(.5,.025,'Both paired methods identify the same macro sign. Hypothetical onset contract; deterministic bounds, not confidence intervals.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.07,1,.92]);fig.savefig(out/'structure_ablation.png',dpi=180);fig.savefig(out/'structure_ablation.svg');plt.close(fig)
    with (out/'numeric_plot_data.csv').open('w',encoding='utf-8',newline='') as f:w=csv.writer(f);w.writerow(['method','lower_raw_auc_difference','upper_raw_auc_difference']);w.writerows([[name,*interval] for name,interval,color in data])
    h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();(out/'provenance.json').write_text(json.dumps({'source_hashes':{str(p.relative_to(ROOT)):h(p) for p in [a,b]},'plot_script_sha256':h(Path(__file__)),'units':'100 times raw AUC difference; percentage points'},indent=2)+'\n');print(out/'structure_ablation.png')
if __name__=='__main__':main()
