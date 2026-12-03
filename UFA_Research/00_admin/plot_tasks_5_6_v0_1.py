"""Scientific figures for conditional decisions and observed annotation spacing."""
from pathlib import Path
from fractions import Fraction
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    source=ROOT/'06_experiments/results/decision_usefulness_v0_1/result.json';d=json.loads(source.read_text());out=ROOT/'05_figures/decision_usefulness_v0_1';out.mkdir(exist_ok=True)
    summaries=d['session_summary'];fig,(ax,bx,cx)=plt.subplots(1,3,figsize=(14,5.2),gridspec_kw={'width_ratios':[1.5,1,1]})
    labels=[r['metric']+' '+r['method'].replace('_',' ') for r in summaries];left=[0]*len(labels)
    for key,col in [('U','#4477aa'),('W','#cc6677'),('tie','#228833'),('unidentified','#bbbbbb')]:
        values=[r[key] for r in summaries];ax.barh(range(len(labels)),values,left=left,color=col,label=key)
        for i,v in enumerate(values):
            if v:ax.text(left[i]+v/2,i,str(v),ha='center',va='center',fontsize=9)
        left=[a+b for a,b in zip(left,values)]
    ax.set_yticks(range(len(labels)),labels);ax.invert_yaxis();ax.set_xlim(0,12);ax.set_xticks([0,4,8,12]);ax.set_xlabel('Recorded sessions (12 total)');ax.set_title('Strict winner at zero margin')
    handles,legend_labels=ax.get_legend_handles_labels();fig.legend(handles,legend_labels,loc='lower left',bbox_to_anchor=(.10,.065),ncol=4,fontsize=8,title='Session status',title_fontsize=8)
    for axis,metric in [(bx,'AUC'),(cx,'AP')]:
        rows=[r for r in d['macro_frontiers'] if r['metric']==metric]
        axis.barh(range(len(rows)),[r['strict_margin_frontier_pp'] for r in rows],color=['#999999' if r['method']=='marginal_outer' else '#eeaa33' if r['method']=='unordered_paired' else '#4477aa' for r in rows])
        axis.set_yticks(range(len(rows)),[r['method'].replace('_',' ') for r in rows]);axis.invert_yaxis();axis.set_xlabel(metric+' improvement frontier\n(percentage points)');axis.set_title(metric+' macro: '+('W' if metric=='AUC' else 'U')+' favored')
    fig.suptitle('Shared labels add conditional model-comparison decisions')
    fig.text(.5,.025,'Frontier is an excluded endpoint: margins must be strictly smaller. No operational minimum gain has been justified. Same inspected corpus.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.14,1,.94]);fig.savefig(out/'decisions_and_frontiers.png',dpi=180);fig.savefig(out/'decisions_and_frontiers.svg');plt.close(fig)
    (out/'provenance.json').write_text(json.dumps({'input_sha256':sha(source),'script_sha256':sha(Path(__file__)),'counts_are_dependent_recorded_sessions':True,'frontier_units':'100 times raw metric difference'},indent=2)+'\n',encoding='utf-8')
    timing=ROOT/'04_data/onset_timing_evidence_v0_1';files=json.loads((timing/'files.json').read_text());allgaps=[]
    for record in json.loads((timing/'gap_records.json').read_text())['records']:allgaps.extend(g/1e6 for g in record['post_onset_gap_ns'])
    allgaps.sort();tout=ROOT/'05_figures/onset_timing_evidence_v0_1';tout.mkdir(exist_ok=True)
    fig,(ax,bx)=plt.subplots(1,2,figsize=(12,5));ax.step(allgaps,[(i+1)/len(allgaps) for i in range(len(allgaps))],where='post',color='#4477aa');ax.axvline(200,color='#cc6677',ls='--',label='200 ms reference');ax.set_xlabel('Observed post-onset message gap (ms)');ax.set_ylabel('Empirical cumulative fraction');ax.set_title('All 2,166 observed inter-message gaps');ax.legend(fontsize=9)
    bx.plot([r['median_gap_ns']/1e6 for r in files],range(len(files)),'o',ms=3,color='#4477aa',label='Median gap');bx.plot([r['maximum_gap_ns']/1e6 for r in files],range(len(files)),'x',ms=4,color='#cc6677',label='Maximum gap');bx.axvline(200,color='gray',ls='--');bx.set_xlabel('Post-onset message gap (ms)');bx.set_ylabel('Annotation file index (all 37)');bx.set_title('Per-file spacing, original inventory order');bx.legend(fontsize=8)
    fig.suptitle('Released status-message spacing does not measure initial fault latency');fig.text(.5,.025,'CSV timestamp spacings only. No physical onset reference, first-message delay or replacement uncertainty width is inferred.',ha='center',fontsize=9);fig.tight_layout(rect=[0,.07,1,.94]);fig.savefig(tout/'annotation_spacing.png',dpi=180);fig.savefig(tout/'annotation_spacing.svg');plt.close(fig)
    (tout/'provenance.json').write_text(json.dumps({'source_hashes':{str(p.relative_to(ROOT)):sha(p) for p in [timing/'files.json',timing/'result.json',timing/'gap_records.json']},'script_sha256':sha(Path(__file__)),'spacing_units':'milliseconds','not_initial_onset_latency':True},indent=2)+'\n',encoding='utf-8')
    print('Generated two figure pairs with input provenance.')
if __name__=='__main__':main()
