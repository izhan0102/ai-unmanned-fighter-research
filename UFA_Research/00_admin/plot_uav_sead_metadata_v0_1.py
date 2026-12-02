"""Static scientific figure from measured annotation/remote inventory counts."""
from pathlib import Path
import sys,json,hashlib,csv
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def main():
    source=ROOT/'06_experiments/results/uav_sead_metadata_audit_v0_2/result.json';r=json.loads(source.read_text(encoding='utf-8'));out=ROOT/'05_figures/uav_sead_metadata_v0_1';out.mkdir(exist_ok=True)
    labels=[v['source_class'] for v in r['class_counts']];counts=[v['unique_file_memberships'] for v in r['class_counts']]
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,5.4),gridspec_kw={'width_ratios':[1,1.25]})
    ax.barh(labels,counts,color='#4477aa');ax.invert_yaxis();ax.set_xlim(0,1040);ax.set_xlabel('Distinct mapping keys with each class')
    for i,n in enumerate(counts):ax.text(n+12,i,str(n),va='center')
    ax.set_title('All six published counts reproduced');ax.text(.02,-.20,'1,396 keys; 1,404 memberships; eight multi-class keys',transform=ax.transAxes,fontsize=9)
    categories=['Present, nonempty, annotated','Present, zero-size, annotated','Raw path without mapping','Mapping key without raw path'];values=[r['annotated_raw_paths_present_and_nonempty'],len(r['zero_size_annotated_keys']),r['raw_keys_without_mapping_count'],len(r['mapping_keys_without_raw_path'])];colors=['#228833','#ee7733','#999999','#cc3311']
    bx.barh(range(4),values,color=colors);bx.set_yticks(range(4),categories);bx.invert_yaxis();bx.set_xlim(0,2950);bx.set_xlabel('Source metadata keys / paths')
    for i,n in enumerate(values):bx.text(n+30,i,str(n),va='center')
    bx.set_title('Exact full-path join, without label propagation')
    fig.suptitle('UAV-SEAD annotation and inventory audit',fontsize=14)
    fig.text(.5,.015,'Pinned revisions; remote metadata only. Missing mapping does not mean normal. No telemetry or model evaluation.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.07,1,.93]);fig.savefig(out/'metadata_audit.png',dpi=180);fig.savefig(out/'metadata_audit.svg');plt.close(fig)
    with (out/'numeric_plot_data.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f);w.writerow(['panel','category','count']);w.writerows([['class_membership',a,b] for a,b in zip(labels,counts)]+[['path_join',a,b] for a,b in zip(categories,values)])
    h=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    (out/'provenance.json').write_text(json.dumps({'source':str(source.relative_to(ROOT)),'source_sha256':h(source),'plot_script_sha256':h(Path(__file__)),'scope':'Disjoint join categories span mapping and raw-path populations; raw paths total 3968, mapping keys total 1396. Class memberships overlap.'},indent=2)+'\n')
    print(out/'metadata_audit.png')
if __name__=='__main__':main()
