"""Plot recorded internal validation results; no model fitting or retuning."""
from pathlib import Path
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


def main():
    source=ROOT/'06_experiments/results/rul_checkpoint_v0_1/summary.json'
    predictions=source.with_name('predictions.csv')
    summary=json.loads(source.read_text());rows=list(csv.DictReader(predictions.open(encoding='utf-8')))
    out=ROOT/'05_figures/rul_checkpoint_v0_1';out.mkdir(exist_ok=True)
    arms=['constant','age','sensors','age_sensors'];labels=['Constant','Age only','Sensors/settings','Age + sensors']
    fig,axes=plt.subplots(1,3,figsize=(12,4.5))
    rmse=[summary['models'][a]['rmse_cycles'] for a in arms]
    axes[0].barh(labels,rmse,color=['#5a6573','#798696','#27816e','#247b99']);axes[0].invert_yaxis()
    for i,value in enumerate(rmse):axes[0].text(value+.4,i,f'{value:.2f}',va='center',fontsize=9)
    axes[0].set_xlim(0,max(rmse)*1.22);axes[0].set_xlabel('RMSE (cycles)');axes[0].set_title('Point prediction: lower is better',fontsize=10)
    coverage=[summary['models'][a]['empirical_coverage']*100 for a in arms]
    axes[1].barh(labels,coverage,color='#247b99');axes[1].invert_yaxis();axes[1].axvline(90,color='#b54e43',linestyle='--',label='Nominal 90%')
    axes[1].set_xlim(0,108);axes[1].set_xlabel('Observed interval coverage (%)');axes[1].set_title('20 internal validation engines',fontsize=10)
    for i,a in enumerate(arms):axes[1].text(coverage[i]+1,i,f"{summary['models'][a]['covered_engines']}/20",va='center',fontsize=9)
    axes[1].legend(loc='lower right',fontsize=8)
    selected=sorted([r for r in rows if r['split']=='validation' and r['arm']=='age_sensors'],key=lambda r:float(r['true_rul_cycles']))
    x=np.arange(len(selected));point=np.array([float(r['prediction_cycles']) for r in selected]);lo=np.array([float(r['lower_cycles']) for r in selected]);hi=np.array([float(r['upper_cycles']) for r in selected])
    axes[2].vlines(x,lo,hi,color='#94b9c9',alpha=.8);axes[2].scatter(x,point,s=15,color='#247b99',label='Prediction')
    axes[2].scatter(x,[float(r['true_rul_cycles']) for r in selected],marker='x',color='#b54e43',s=25,label='True RUL')
    axes[2].set_xlabel('Units sorted by true RUL (display only)',fontsize=9);axes[2].set_ylabel('Remaining cycles');axes[2].set_title('Age + sensors: every validation case',fontsize=10);axes[2].legend(fontsize=8)
    for ax in axes:ax.spines[['top','right']].set_visible(False)
    fig.suptitle('Frozen FD001 cycle-100 feasibility check — standard fitted baselines',fontsize=12)
    fig.text(.5,.015,'One internal split; simulated civil engines; no official test evaluation, novelty claim or aircraft deployment guarantee.',ha='center',fontsize=8)
    fig.tight_layout(rect=(0,.045,1,.93));fig.savefig(out/'checkpoint_comparison.png',dpi=180,bbox_inches='tight');fig.savefig(out/'checkpoint_comparison.svg',bbox_inches='tight');plt.close(fig)
    (out/'plot_data.json').write_text(json.dumps({'models':summary['models'],'validation_age_sensor_rows':selected},indent=2),encoding='utf-8')
    (out/'provenance.json').write_text(json.dumps({'source_summary':str(source.relative_to(ROOT)),'summary_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
        'predictions_sha256':hashlib.sha256(predictions.read_bytes()).hexdigest(),'script_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        'matplotlib':matplotlib.__version__,'refit':False},indent=2),encoding='utf-8')
    print('Generated point/interval comparison, individual cases and numeric plotting provenance.')


if __name__=='__main__':main()
