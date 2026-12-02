"""Plot all frozen comparisons without selecting favourable groups."""
from pathlib import Path
import sys,json,csv,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
    source=ROOT/'06_experiments/results/alfa_family_date_robustness_v0_1';out=ROOT/'05_figures/alfa_family_date_robustness_v0_1';out.mkdir(exist_ok=True)
    result=json.loads((source/'result.json').read_text());rr=list(csv.DictReader((source/'paired_session_effects.csv').open()))
    blocks=[('ridge','session'),('logistic','session'),('ridge','date'),('logistic','date')];labels=[f'{a.title()} / {b} holdout' for a,b in blocks]
    fig,(ax,bx)=plt.subplots(1,2,figsize=(13,6),gridspec_kw={'width_ratios':[1,1.4]});colors=['#2166ac','#67a9cf','#b2182b','#ef8a62']
    for j,((family,group),label,color) in enumerate(zip(blocks,labels,colors)):
        r=next(v for v in result['comparisons'] if (v['family'],v['grouping'])==(family,group));ax.barh(j,100*r['mean_paired_delta_ap'],color=color)
        ax.text(100*r['mean_paired_delta_ap']+.04,j,f"{100*r['mean_paired_delta_ap']:.2f}",va='center')
        subset=sorted([r for r in rr if (r['family'],r['grouping'])==(family,group)],key=lambda r:r['session']);ys=list(range(12));offset=(j-1.5)*.15
        bx.scatter([100*float(r['delta_ap_include_minus_quarantine']) for r in subset],[y+offset for y in ys],label=label,color=color,s=28)
    ax.set_yticks(range(4),labels);ax.invert_yaxis();ax.set_xlim(0,2.5);ax.set_xlabel('Mean AP difference (percentage points)');ax.set_title('Common 12-session aggregation')
    bx.set_yticks(range(12),[r['session'][5:] for r in subset]);bx.invert_yaxis();bx.axvline(0,color='black',lw=.8);bx.set_xlabel('AP difference (percentage points)');bx.set_ylabel('Filename session key (2018-MM-DD-hour)');bx.set_title('All individual session effects');bx.legend(fontsize=8,loc='lower right')
    fig.suptitle('Assume unlabelled recording is normal minus quarantine it',fontsize=13)
    fig.text(.5,.015,'Offline same-corpus sensitivity; AP is not accuracy. Keys are proxies, not verified independent flights. No confidence intervals.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.045,1,.94]);fig.savefig(out/'robustness.png',dpi=170);fig.savefig(out/'robustness.svg');plt.close(fig)
    shutil.copyfile(source/'paired_session_effects.csv',out/'numeric_plot_data.csv')
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    provenance={'script_sha256':sha(Path(__file__)),'sources':{str(p.relative_to(ROOT)):sha(p) for p in [source/'result.json',source/'paired_session_effects.csv']},'includes_all_48_effects':True,'units':'AP percentage points; 100 times raw AP difference','prior_reference':'Ridge/session reused; other three cells newly fitted.'}
    (out/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n');print(out/'robustness.png')
if __name__=='__main__':main()
