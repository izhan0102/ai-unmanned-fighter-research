"""Assemble public manuscript kit from the archive after building all six PDFs."""
from pathlib import Path
import zipfile,hashlib,json
base=Path(__file__).resolve().parent
root=base.parents[1]
data={'README.md':(base/'README.md').read_bytes()}
for stem in ['Preprint','Anonymous','IEEE','Springer','Elsevier','ACM']:
    data['PDF/'+stem+'.pdf']=(base/(stem+'.pdf')).read_bytes()
    for item in ('body.tex','refs.tex','transfer.pdf','main.tex'):
        data['Source/'+stem+'/'+item]=(base/(stem+'.tex' if item=='main.tex' else item)).read_bytes()
for name in ['sensitivity.py','sensitivity.json','lp_checks.json','plot.py','verify_lp.py','transfer.png']:
    data['analysis/09_compilation/paper_v1/'+name]=(base/name).read_bytes()
inputs=json.loads((base/'sensitivity.json').read_text())['inputs']
for name in [*inputs,'paired_onset_ap_v0_1/sessions.csv','paired_onset_auc_bounds_v0_1/session_bounds.csv']:
    src='06_experiments/results/'+name
    data['analysis/'+src]=(root/src).read_bytes()
    if name in inputs:
        assert hashlib.sha256(data['analysis/'+src]).hexdigest()==inputs[name]
data['SHA256SUMS.txt']=''.join(hashlib.sha256(b).hexdigest()+'  '+n+'\n' for n,b in sorted(data.items())).encode()
with zipfile.ZipFile(base/'Publication-kit.zip','w') as z:
    for n,b in sorted(data.items()):
        assert b'@gmail.com' not in b
        z.writestr(zipfile.ZipInfo(n,(2026,12,19,0,0,0)),b,compress_type=zipfile.ZIP_DEFLATED)
print(len(data),'files')
