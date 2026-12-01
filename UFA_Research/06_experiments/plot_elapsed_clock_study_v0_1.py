from pathlib import Path
from fractions import Fraction
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


if __name__=='__main__':
    source=ROOT/'06_experiments/results/elapsed_clock_study_v0_1/scenario_metrics.csv'
    rows=list(csv.DictReader(source.open()));out=ROOT/'05_figures/elapsed_clock_study_v0_1';out.mkdir(parents=True,exist_ok=True)
    labels=['Raw/source-backed\nmicroseconds','Actual grouped\ndatetime literals','Controlled raw ticks\ninterpreted as ns']
    fig,axes=plt.subplots(1,2,figsize=(12,5))
    for ax,key,title,unit in zip(axes,['elapsed_seconds_exact','mean_interval_rate_hz_exact'],
        ['Elapsed time for the 555-point segment','Mean interval rate: 554 intervals / elapsed time'],['Seconds (log scale)','Intervals per second (log scale)']):
        values=[float(Fraction(r[key])) for r in rows]
        bars=ax.bar(range(3),values,color=['#32748b','#a76835','#777777'])
        ax.set_yscale('log');ax.set_xticks(range(3),labels,fontsize=9)
        ax.bar_label(bars,labels=[f'{v:.6g}' for v in values],padding=4,fontsize=9)
        ax.set_ylim(min(values)/3,max(values)*5);ax.set_ylabel(unit);ax.set_title(title,fontsize=11)
        ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    fig.suptitle('One raw-backed source case: time interpretation sensitivity',fontsize=13)
    fig.text(.5,.015,'Same segment reused in every column. Controlled ns case is deterministic, not another flight. Exporter intent remains unresolved.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.07,1,.94]);fig.savefig(out/'time_interpretation_effects.png',dpi=160);fig.savefig(out/'time_interpretation_effects.svg');plt.close(fig)
    (out/'plot_data.json').write_text(json.dumps(dict(scenarios=rows,labels=labels),indent=2))
    (out/'provenance.json').write_text(json.dumps(dict(source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2))
    print('Saved complete-series sensitivity figure and numeric data.')
