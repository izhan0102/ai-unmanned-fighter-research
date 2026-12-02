"""Show all sessions and the macro comparison, with uncertainty-contract limits."""
from pathlib import Path
import sys,csv,json,hashlib,shutil,math
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
    source=ROOT/'06_experiments/results/paired_onset_auc_bounds_v0_1';out=ROOT/'05_figures/paired_onset_auc_bounds_v0_1';out.mkdir(exist_ok=True)
    with (source/'session_bounds.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    r=json.loads((source/'result.json').read_text(encoding='utf-8'));fig,(ax,bx)=plt.subplots(1,2,figsize=(13,6.4),gridspec_kw={'width_ratios':[1.2,1]})
    for j,row in enumerate(rows):
        lower=100*float(row['paired_lower']);upper=100*float(row['paired_upper']);color='#4477aa' if lower>0 else '#cc3311' if upper<0 else '#777777'
        ax.plot([100*float(row['independent_lower']),100*float(row['independent_upper'])],[j,j],color='#cccccc',lw=5,zorder=1)
        ax.plot([lower,upper],[j,j],color=color,lw=3,zorder=2);ax.scatter([100*float(row['reference_auc_difference'])],[j],s=12,color='black',zorder=3)
    ax.set_yticks(range(12),[v['session'][5:] for v in rows]);ax.invert_yaxis();ax.axvline(0,color='black',lw=.8);ax.set_xlabel('AUC(U) − AUC(W), percentage points');ax.set_ylabel('Filename session (2018-MM-DD-hour)');ax.set_title('All 12 sessions: outer grey / exact coloured')
    for j,(name,interval,color) in enumerate([('Separate AUC bounds,\nthen subtract',r['independent_marginal_subtraction_macro_interval'],'#999999'),('Exact paired bound,\nshared labels',r['primary_macro_paired_interval'],'#4477aa')]):
        bx.plot([100*v for v in interval],[j,j],color=color,lw=7,solid_capstyle='butt');bx.scatter([100*v for v in interval],[j,j],color=color,s=25)
    bx.set_yticks([0,1],['Separate AUC bounds,\nthen subtract','Exact paired bound,\nshared labels']);bx.invert_yaxis();bx.set_ylim(1.6,-.6);bx.axvline(0,color='black',lw=.8);bx.set_xlabel('Macro AUC difference, percentage points');bx.set_title('Paired bound identifies the sign')
    ratio=r['independent_width']/r['paired_width'];lo=math.floor(100*r['primary_macro_paired_interval'][0]*10000)/10000;hi=math.ceil(100*r['primary_macro_paired_interval'][1]*10000)/10000;bx.text(.03,.08,f"Interval width reduced {ratio:.1f}×\nMacro bounds (outward rounded):\n[{lo:.4f}, {hi:.4f}] pp",transform=bx.transAxes,fontsize=10)
    fig.suptitle('Model comparison under uncertain sequence-onset labels',fontsize=14);fig.text(.5,.025,'Deterministic bounds under a hypothetical ±0.2 s onset contract; not confidence intervals or guarantees about physical labels.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.06,1,.94]);fig.savefig(out/'paired_onset_bounds.png',dpi=180);fig.savefig(out/'paired_onset_bounds.svg');plt.close(fig)
    shutil.copyfile(source/'session_bounds.csv',out/'numeric_plot_data.csv');h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (out/'provenance.json').write_text(json.dumps({'source_hashes':{str(p.relative_to(ROOT)):h(p) for p in [source/'session_bounds.csv',source/'result.json']},'plot_script_sha256':h(Path(__file__)),'all_sessions_shown':12,'units':'100 times AUC difference; percentage points','no_confidence_intervals':True},indent=2)+'\n');print(out/'paired_onset_bounds.png')
if __name__=='__main__':main()
