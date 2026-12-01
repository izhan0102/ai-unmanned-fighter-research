from pathlib import Path
import sys,json,csv,hashlib
root=Path('UFA_Research');sys.path.insert(0,str(Path('.local_runtime/plotdeps').resolve()))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
source=root/'04_data/cmapss_source_audit/training_run_lengths.csv'
rows=list(csv.DictReader(source.open(encoding='utf-8')))
out=root/'05_figures/cmapss_source_audit';out.mkdir(exist_ok=True)
fig,axes=plt.subplots(2,2,figsize=(9,6),sharex=True)
for ax,subset in zip(axes.flat,['FD001','FD002','FD003','FD004']):
 values=[int(r['observed_training_run_cycles']) for r in rows if r['subset']==subset]
 ax.hist(values,bins=range(100,581,30),color='#277e8e',edgecolor='white')
 ax.set_title(f'{subset}: {len(values)} simulated training units',fontsize=10)
 ax.set_xlabel('Observed training trajectory length (cycles)');ax.set_ylabel('Units')
 ax.spines[['top','right']].set_visible(False)
fig.suptitle('NASA-linked C-MAPSS source audit — no predictive model fitted',fontsize=12)
fig.text(.5,.015,'Simulated commercial turbofan degradation data. These are observed training lengths, not predicted remaining life or fighter validation.',ha='center',fontsize=8)
fig.tight_layout(rect=(0,.04,1,.94));fig.savefig(out/'training_run_lengths.png',dpi=180);fig.savefig(out/'training_run_lengths.svg');plt.close(fig)
(out/'provenance.json').write_text(json.dumps({'source':str(source.relative_to(root)),'sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'matplotlib':matplotlib.__version__,'model_fit':False,'test_labels_used':False},indent=2),encoding='utf-8')
print('Plotted training-data descriptive counts only.')
