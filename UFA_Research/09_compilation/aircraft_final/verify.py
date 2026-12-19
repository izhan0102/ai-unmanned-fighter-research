"""Replay numerical experiments in isolation, keeping the archived timings intact."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import tempfile

D = Path(__file__).resolve().parent
runs = {
    'audit.py': ['audit.csv','audit.json','inverse.csv'],
    'validate.py': ['binary_checks.csv'],
    'benchmark.py': ['small.csv', 'files.csv', 'candidates.csv', 'benchmark.json'],
    'followup.py': ['attainment.json','secondary.csv', 'followup.json'],
    'transfer.py': ['transfer.csv', 'transfer.json'],
    'batch_study.py': ['batch.csv', 'batch.json', 'failure_family.csv'],
}

def values(path):
    if path.suffix == '.csv':
        return path.read_text().splitlines()
    obj = json.loads(path.read_text())
    if path.name == 'benchmark.json':
        obj.pop('environment')
    if path.name == 'followup.json':
        obj.pop('ms')
    return obj

def replay():
    if not __debug__:
        raise RuntimeError('Run without -O')
    with tempfile.TemporaryDirectory() as root:
        work = Path(root)
        for path in [*D.glob('*.py'), D/'reports.json', D/'gap_records.json', D/'transfer_inputs.json']:
            shutil.copyfile(path, work/path.name)
        for script, outputs in runs.items():
            subprocess.run([sys.executable, '-X', 'utf8', script], cwd=work, check=True)
            for name in outputs:
                if values(work/name) != values(D/name):
                    raise ValueError('Result changed in '+name)
                print('Matched', name, flush=True)

if __name__ == '__main__':
    replay()
