"""Hash research artifacts while excluding transient interpreter/test caches."""
from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[1]
manifest = ROOT / '07_logs' / 'manifest.json'
rows = []
for path in sorted(ROOT.rglob('*')):
    if not path.is_file() or path == manifest:
        continue
    if any(part in {'__pycache__', '.pytest_cache'} for part in path.parts):
        continue
    if path.suffix in {'.pyc', '.pyo'}:
        continue
    rows.append({'path': str(path.relative_to(ROOT)), 'bytes': path.stat().st_size,
                 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()})
manifest.write_text(json.dumps({'archive_origin_date': '2026-11-30',
                               'manifest_generated_utc': datetime.now(timezone.utc).isoformat(),
                               'files': rows}, indent=2),
                    encoding='utf-8')
print(f'Hashed {len(rows)} research artifacts; interpreter/test caches excluded.')
