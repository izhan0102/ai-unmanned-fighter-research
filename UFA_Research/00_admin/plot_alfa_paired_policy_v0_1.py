"""Show every paired proxy result and descriptive leave-one-proxy sensitivity."""
from pathlib import Path
import csv
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    out=ROOT/'05_figures/alfa_paired_policy_v0_1';assert not out.exists();out.mkdir()
    source=ROOT/'06_experiments/results/alfa_paired_ridge_policy_v0_1/paired_session_differences.csv'
    summary=ROOT/'06_experiments/results/alfa_paired_ridge_policy_v0_1/result.json'
    with source.open(encoding='utf-8',newline='') as stream:
        rows=list(csv.DictReader(stream))
    result=json.loads(summary.read_text());delta=np.array([float(r['delta_ap_include_minus_quarantine']) for r in rows])
    leave=np.array([np.delete(delta,i).mean() for i in range(len(delta))]);labels=[r['session'][5:] for r in rows]
    fig,axes=plt.subplots(1,2,figsize=(12,7),sharey=True,gridspec_kw={'width_ratios':[1.25,1]})
    colors=['#18766d' if d>1e-12 else '#b96524' if d < -1e-12 else '#777777' for d in delta]
    yy=np.arange(len(rows));axes[0].barh(yy,delta,color=colors,height=.65)
    axes[0].scatter(delta[np.abs(delta)<=1e-12],yy[np.abs(delta)<=1e-12],color='#777777',s=20,zorder=3)
    for index,d in enumerate(delta):
        axes[0].text(d+(.004 if d>=0 else -.004),index,f'{d:+.4f}',va='center',ha='left' if d>=0 else 'right',fontsize=8)
    axes[0].set_xlim(-.11,.31);axes[0].set_yticks(yy,labels);axes[0].invert_yaxis()
    axes[0].set_title('Every held-out proxy: paired AP difference',fontsize=12)
    axes[0].set_xlabel('Include assumed-zero training data − quarantine')
    axes[0].set_ylabel('Date-hour proxy (all from one civil-UAV corpus)')
    axes[1].scatter(leave,yy,c=colors,s=40)
    axes[1].axvline(float(delta.mean()),ls='--',color='#5364a8',lw=1.2,label='Mean with all proxies')
    axes[1].set_xlim(-.011,.029)
    axes[1].set_title('Mean difference after omitting each proxy',fontsize=12)
    axes[1].set_xlabel('Descriptive influence check — not a confidence interval')
    axes[1].legend(loc='lower right',frameon=False,fontsize=9)
    for axis in axes:
        axis.axvline(0,color='#333333',lw=.9);axis.grid(axis='x',alpha=.2)
    fig.suptitle('Unknown-label policy sensitivity: a fixed offline ridge baseline',fontsize=14)
    fig.text(.5,.065,f"Macro AP: quarantine {result['macro_session_ap']['quarantine']:.4f}; include {result['macro_session_ap']['include_assumed_zero']:.4f}. "
             f"Mean Δ={float(delta.mean()):+.5f}; median Δ={float(np.median(delta)):+.6f}.",ha='center',fontsize=10)
    fig.text(.5,.025,'Same 46,967 source-labelled evaluation rows; 24 fits; no LLM training, online alarms, significance or deployment claim.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.12,1,.94])
    for suffix in ['png','svg']:
        fig.savefig(out/f'paired_ap_and_influence.{suffix}',dpi=170)
    plt.close(fig)
    with (out/'session_values_and_influence.csv').open('w',encoding='utf-8',newline='') as stream:
        writer=csv.writer(stream);writer.writerow(['session','paired_ap_include_minus_quarantine','mean_delta_if_proxy_omitted'])
        writer.writerows((r['session'],float(d),float(v)) for r,d,v in zip(rows,delta,leave,strict=True))
    (out/'provenance.json').write_text(json.dumps({'date':'2026-12-02','sources':[{'path':str(p.relative_to(ROOT)),
        'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in [source,summary]],
        'plot_script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'scope':'All observed proxy effects and descriptive influence only; no confidence interval, true unknown label or causal interpretation.'},indent=2)+'\n',encoding='utf-8')
    print('Saved all-proxy paired effects, influence values and figure provenance.')

if __name__=='__main__':
    main()
