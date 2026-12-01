"""Descriptive plots of frozen repeated partitions, not confidence intervals."""
from pathlib import Path
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np


def main():
    source=ROOT/'06_experiments/results/rul_split_robustness_v0_1'
    rows=list(csv.DictReader((source/'per_split_metrics.csv').open()))
    paired=list(csv.DictReader((source/'paired_rmse.csv').open()))
    summary=json.loads((source/'summary.json').read_text())
    out=ROOT/'05_figures/rul_split_robustness_v0_1';out.mkdir(exist_ok=True)
    arms=['constant','age','sensors','age_sensors','checkpoint_constant']
    labels=['All-cycle\nconstant','Age only','Sensors','Age +\nsensors','Checkpoint\nconstant']
    fig,axes=plt.subplots(1,3,figsize=(13,4.8))
    for i,arm in enumerate(arms):
        selected=[r for r in rows if r['arm']==arm]
        jitter=np.linspace(-.12,.12,len(selected))
        rmse=[float(r['rmse_cycles']) for r in selected]
        coverage=[100*float(r['empirical_coverage']) for r in selected]
        axes[0].scatter(i+jitter,rmse,color='#267b92',s=22,alpha=.8)
        axes[0].plot([i-.2,i+.2],[np.mean(rmse)]*2,color='#b34e43',linewidth=2)
        axes[1].scatter(i+jitter,coverage,color='#267b92',s=22,alpha=.8)
    axes[0].set_ylabel('RMSE (cycles)');axes[0].set_title('All split results; red bars are means',fontsize=10)
    axes[1].axhline(90,color='#b34e43',linestyle='--',linewidth=1.5)
    axes[1].set_ylabel('Observed coverage (%)');axes[1].set_ylim(50,103);axes[1].set_title('Nominal 90%; each split has 20 units',fontsize=10)
    for ax in axes[:2]:ax.set_xticks(range(5),labels,fontsize=8)
    for arm,color in [('sensors','#5f8b4c'),('age_sensors','#267b92')]:
        values=[float(r['delta_rmse_cycles']) for r in paired if r['arm']==arm and r['baseline']=='checkpoint_constant']
        axes[2].plot(range(1,11),values,'o-',color=color,label=arm.replace('_',' + '),markersize=4)
    axes[2].axhline(0,color='#b34e43',linestyle='--',linewidth=1.5)
    axes[2].set_xlabel('Predeclared split index');axes[2].set_ylabel('Model RMSE − checkpoint-constant RMSE')
    axes[2].set_title('Paired differences; negative favors model',fontsize=10);axes[2].legend(fontsize=8)
    for ax in axes:ax.spines[['top','right']].set_visible(False)
    fig.suptitle('FD001 cycle-100 repeated-split feasibility audit',fontsize=13)
    fig.text(.5,.015,'Ten overlapping partitions of the same 100 simulated units; 87 distinct units appeared in validation. No significance or aircraft guarantee.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.05,1,.94));fig.savefig(out/'repeated_split_results.png',dpi=180,bbox_inches='tight');fig.savefig(out/'repeated_split_results.svg',bbox_inches='tight');plt.close(fig)
    (out/'plot_data.json').write_text(json.dumps({'per_split':rows,'paired_rmse':paired,'aggregate':summary['aggregate']},indent=2),encoding='utf-8')
    (out/'provenance.json').write_text(json.dumps({'source_directory':str(source.relative_to(ROOT)),
        'source_hashes':{name:hashlib.sha256((source/name).read_bytes()).hexdigest() for name in ['summary.json','per_split_metrics.csv','paired_rmse.csv']},
        'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),'matplotlib':matplotlib.__version__,'refit':False},indent=2),encoding='utf-8')
    print('Plotted every split, nominal-versus-observed coverage and paired baseline differences.')


if __name__=='__main__':main()
