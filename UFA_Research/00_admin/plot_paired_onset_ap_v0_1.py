"""Plot every AP session range and the macro comparison, with scope labels."""
from pathlib import Path
from fractions import Fraction
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
    source=ROOT/'06_experiments/results/paired_onset_ap_v0_1';out=ROOT/'05_figures/paired_onset_ap_v0_1';out.mkdir(exist_ok=True)
    rows=list(csv.DictReader((source/'sessions.csv').open(encoding='utf-8')));result=json.loads((source/'result.json').read_text())
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,6),gridspec_kw={'width_ratios':[1.3,1]})
    for i,r in enumerate(rows):
        ax.plot([100*float(r['marginal_outer_lower']),100*float(r['marginal_outer_upper'])],[i,i],color='#bbbbbb',lw=5,label='Separate marginal outer' if i==0 else None)
        ax.plot([100*float(r['paired_lower']),100*float(r['paired_upper'])],[i,i],color='#4477aa',lw=2,label='Shared-label sharp range' if i==0 else None)
    ax.set_yticks(range(len(rows)),[r['session'] for r in rows]);ax.invert_yaxis();ax.axvline(0,color='black',lw=.8);ax.set_xlabel('AP(U) - AP(W), percentage points');ax.set_title('All 12 recorded sessions');ax.legend(fontsize=8)
    for i,(name,key,col) in enumerate([('Separate marginal outer','marginal_macro_outer_interval','#999999'),('Shared-label sharp range','paired_macro_interval','#4477aa')]):
        bx.plot([100*v for v in result[key]],[i,i],lw=5,color=col,label=name)
    bx.set_yticks([0,1],['Marginal outer','Shared labels']);bx.set_ylim(1.6,-.6);bx.axvline(0,color='black',lw=.8);bx.set_xlabel('Macro AP difference, percentage points');bx.set_title('Both macro ranges favor U')
    fig.suptitle('Onset-label sensitivity of frozen model comparisons')
    fig.text(.5,.025,'Same inspected corpus; hypothetical +/-0.2 s onset bands. Ranges are not confidence intervals or aircraft performance guarantees.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.065,1,.94]);fig.savefig(out/'paired_ap_bounds.png',dpi=180);fig.savefig(out/'paired_ap_bounds.svg');plt.close(fig)
    h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (out/'provenance.json').write_text(json.dumps({'source_hashes':{str(p.relative_to(ROOT)):h(p) for p in [source/'sessions.csv',source/'result.json']},'script_sha256':h(Path(__file__)),'units':'100 times raw AP difference; percentage points'},indent=2)+'\n',encoding='utf-8')
    details=json.loads((source/'details.json').read_text());records=[]
    for drop in details:
        remaining=[d for d in details if d is not drop]
        lo=sum((Fraction(d['bounds']['difference']['lower_exact']) for d in remaining),Fraction())/11
        hi=sum((Fraction(d['bounds']['difference']['upper_exact']) for d in remaining),Fraction())/11
        records.append({'removed_session':drop['session'],'macro_lower':float(lo),'macro_upper':float(hi)})
    (source/'group_deletion_sensitivity.json').write_text(json.dumps({'posthoc':True,'scope':'Every single-session deletion; descriptive stress check, not independent validation.','records':records},indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'plot':str(out/'paired_ap_bounds.png'),'negative_even_at_upper_bound':[r for r in records if r['macro_upper']<0]},indent=2))
if __name__=='__main__':main()
