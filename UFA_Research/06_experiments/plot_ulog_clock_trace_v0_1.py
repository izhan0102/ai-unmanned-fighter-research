"""Visualize verified timestamp identity; no model-performance interpretation."""
from pathlib import Path
import csv,hashlib,json,sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent/'.local_runtime/plotdeps'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt


if __name__=='__main__':
    checkpath=ROOT/'07_logs/part_38_raw_clock_checks.json'
    checks=json.loads(checkpath.read_text());extra=checks['additional_complete_csv_timestamp_check']
    if not checks['passed'] or not extra['contiguous']:raise RuntimeError('No verified contiguous match; do not generate a positive lineage figure')
    metapath=ROOT/'04_data/ulog_full_member_v0_1/parsed_timestamp_metadata.json'
    raw=json.loads(metapath.read_text())['vehicle_status_timestamps']
    csvpath=ROOT/'04_data/idfds_content_audit_v0_1/source_members/lap_032_vehicle_status.csv'
    with csvpath.open(newline='',encoding='utf-8-sig') as f:topic=[int(r['timestamp']) for r in csv.DictReader(f)]
    start=extra['start_indices'][0];block=raw[start:start+len(topic)]
    differences=[r['timestamp_integer']-v for r,v in zip(block,topic)];assert len(differences)==555 and not any(differences)
    comparepath=ROOT/'04_data/idfds_content_audit_v0_1/time_literal_comparisons.csv'
    comparison=next(r for r in csv.DictReader(comparepath.open()) if r['grouped_id']=='32')
    raw_step=(block[1]['timestamp_integer']-block[0]['timestamp_integer'])/1000000
    display_step=float(comparison['displayed_datetime_step_seconds'])
    out=ROOT/'05_figures/ulog_clock_trace_v0_1';out.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(11,4.8))
    axes[0].plot(range(1,556),differences,color='#32748b');axes[0].set_ylim(-1,1)
    axes[0].set_xlabel('Topic CSV row (first complete matching raw block)')
    axes[0].set_ylabel('Raw minus CSV integer timestamp');axes[0].set_title('All 555 timestamp integers match exactly')
    axes[1].bar([0,1],[raw_step,display_step],color=['#32748b','#a76835'])
    axes[1].set_yscale('log');axes[1].set_ylim(.0001,2)
    axes[1].set_xticks([0,1],['Raw step using\ndocumented microseconds','Grouped datetime\nliteral step'],fontsize=9)
    axes[1].set_ylabel('First-step duration in seconds (log scale)');axes[1].set_title('One raw-backed step: two time representations')
    for ax in axes:ax.grid(axis='y',alpha=.15);ax.set_axisbelow(True)
    fig.suptitle('Source-clock trace for top-level lap 32',fontsize=13)
    fig.text(.5,.015,'One source case. Not full-channel validation, actual UTC dating, exporter-code attribution or model performance.',ha='center',fontsize=9)
    fig.tight_layout(rect=[0,.07,1,.94]);fig.savefig(out/'raw_clock_trace.png',dpi=160);fig.savefig(out/'raw_clock_trace.svg');plt.close(fig)
    (out/'plot_data.json').write_text(json.dumps(dict(timestamp_differences=differences,raw_step_seconds=raw_step,
        displayed_datetime_step_seconds=display_step,matching_raw_start_indices=extra['start_indices']),indent=2))
    (out/'provenance.json').write_text(json.dumps(dict(inputs={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [checkpath,metapath,csvpath,comparepath]},
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest()),indent=2))
    print('Saved raw-clock identity figure and numeric data.')
