"""Independent byte/clock check directly against original ZIP members."""
from pathlib import Path
from decimal import Decimal
from fractions import Fraction
import csv,hashlib,io,json,zipfile
ROOT=Path(__file__).resolve().parents[1]
def main():
    folder=ROOT/'04_data/onset_timing_evidence_v0_1';saved=json.loads((folder/'files.json').read_text());summary=json.loads((folder/'result.json').read_text())
    acquisition=json.loads((ROOT/'04_data/alfa_population_annotation_v0_1/acquisition.json').read_text())
    archive=ROOT.parent/acquisition['archive']['local_path']
    assert archive.stat().st_size==acquisition['archive']['bytes']
    digest=hashlib.sha256()
    with archive.open('rb') as f:
        while data:=f.read(1048576):digest.update(data)
    assert digest.hexdigest()==acquisition['archive']['sha256']
    pooled=[];records=[];gap_records=[]
    with zipfile.ZipFile(archive) as z:
        for row in saved:
            raw=z.read(row['member']);assert hashlib.sha256(raw).hexdigest()==row['source_sha256']
            values=list(csv.reader(io.StringIO(raw.decode('utf-8-sig'))));assert values[0]==['%time','field.data']
            ts=[Decimal(v[0]) for v in values[1:]];assert all(v==v.to_integral_value() for v in ts)
            gaps=[int(ts[j]-ts[j-1]) for j in range(1,len(ts))];pooled.extend(gaps)
            gap_records.append({'member':row['member'],'post_onset_gap_ns':gaps})
            ordered=sorted(gaps);n=len(ordered);middle=Fraction(ordered[n//2]) if n%2 else Fraction(ordered[n//2-1]+ordered[n//2],2)
            assert float(middle)==row['median_gap_ns'] and max(gaps)==row['maximum_gap_ns']
            assert sum(g>200000000 for g in gaps)==row['gaps_over_200ms']
            assert int(ts[0])==row['first_message_ns'] and len(ts)==row['rows']
            records.append({'member':row['member'],'gap_count':len(gaps),'median_exact_ns':str(middle)})
    ordered=sorted(pooled);median_exact=Fraction(ordered[len(ordered)//2-1]+ordered[len(ordered)//2],2)
    assert len(pooled)==2166 and float(median_exact)==summary['median_gap_ns']
    assert sum(v>200000000 for v in pooled)==summary['gaps_over_200ms']==1693
    (folder/'gap_records.json').write_text(json.dumps({'units':'integer nanoseconds','meaning':'Differences between successive released status-message timestamps, not first-message latency','records':gap_records},indent=2)+'\n',encoding='utf-8')
    out={'passed':True,'zip_sha256_verified':True,'annotation_members_checked':len(saved),'annotation_rows':sum(r['rows'] for r in saved),'post_onset_gaps_checked':len(pooled),'median_exact_ns':str(median_exact),'no_initial_latency_claim':True,'scope':'Independent ZIP-backed decimal timestamp parsing; still the same automated research process. No physical onset reference is present.','records':records}
    (ROOT/'07_logs/part_84_timing_checks.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in out.items() if k!='records'}))
if __name__=='__main__':main()
