"""Plot every fixed-control session and keep the influence warning visible."""
from pathlib import Path
import sys,csv,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
    source=ROOT/'06_experiments/results/alfa_class_mass_control_v0_1';out=ROOT/'05_figures/alfa_class_mass_control_v0_1';out.mkdir(exist_ok=True)
    with (source/'paired_effects.csv').open(encoding='utf-8',newline='') as f:rows=list(csv.DictReader(f))
    result=json.loads((source/'result.json').read_text(encoding='utf-8'));primary=result['comparisons']['U_minus_W_ap']
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,6.8),sharey=True,gridspec_kw={'width_ratios':[1,1.1]});ys=list(range(12))
    for offset,arm,color,label in [(-.16,'Q','#228833','Q: quarantine'),(0,'W','#ee7733','W: class-mass control'),(.16,'U','#4477aa','U: include as zero')]:ax.scatter([float(r[arm+'_ap']) for r in rows],[y+offset for y in ys],s=32,color=color,label=label)
    labels=[r['session'][5:] for r in rows];ax.set_yticks(ys,labels);ax.invert_yaxis();ax.set_xlim(0,1.04);ax.set_xlabel('Average precision');ax.set_ylabel('Filename session key (2018-MM-DD-hour)');ax.set_title('Same evaluation rows and preprocessing');ax.legend(fontsize=8,loc='lower left')
    delta=[100*float(r['U_minus_W_ap']) for r in rows];bx.barh(ys,delta,color=['#4477aa' if v>=0 else '#cc3311' for v in delta]);bx.axvline(0,color='black',lw=.8);bx.axvline(100*primary['mean'],color='#555555',ls='--',lw=1,label=f"Mean: {100*primary['mean']:+.2f} pp");bx.set_xlabel('AP(U) − AP(W), percentage points');bx.set_title('All 12 primary paired effects');bx.legend(fontsize=9,loc='lower right')
    fig.suptitle('Class-mass matching does not reproduce the inclusion effect',fontsize=13)
    fig.text(.5,.065,f"Median: {100*primary['median']:+.4f} pp. Remove largest positive group: {100*primary['leave_one_session_mean_range'][0]:+.2f} pp mean.",ha='center',fontsize=10)
    fig.text(.5,.025,'Offline same-corpus diagnostic; AP is not accuracy. Group keys are proxies. No confidence intervals or physical label certification.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.11,1,.94]);fig.savefig(out/'class_mass_control.png',dpi=180);fig.savefig(out/'class_mass_control.svg');plt.close(fig)
    shutil.copyfile(source/'paired_effects.csv',out/'numeric_plot_data.csv');h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (out/'provenance.json').write_text(json.dumps({'source_hashes':{str(p.relative_to(ROOT)):h(p) for p in [source/'paired_effects.csv',source/'result.json']},'plot_script_sha256':h(Path(__file__)),'all_sessions_included':12,'effect_units':'100 times raw AP difference; percentage points','note':'Group-deletion mean is descriptive influence, not a confidence interval.'},indent=2)+'\n');print(out/'class_mass_control.png')
if __name__=='__main__':main()
