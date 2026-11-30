"""Archive primary-source PDFs and page-labelled extraction for methods review."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import urllib.request
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    'P18': ('https://aclanthology.org/2021.emnlp-main.779.pdf', 'https://aclanthology.org/2021.emnlp-main.779.bib'),
    'P19': ('https://arxiv.org/pdf/2201.11227v1', None),
    'P20': ('https://aclanthology.org/2020.acl-main.442.pdf', 'https://aclanthology.org/2020.acl-main.442.bib'),
    'P21': ('https://aclanthology.org/2021.acl-long.84.pdf', 'https://aclanthology.org/2021.acl-long.84.bib'),
    'P22': ('https://aclanthology.org/2023.tacl-1.69.pdf', 'https://aclanthology.org/2023.tacl-1.69.bib'),
    'P23': ('https://aclanthology.org/2023.emnlp-main.159.pdf', 'https://aclanthology.org/2023.emnlp-main.159.bib')}


def fetch(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Academic methods review'}), timeout=60) as response:
        return response.read()


def one(item):
    identifier, (url, bib_url) = item
    target = ROOT / '01_sources/papers' / f'{identifier}.pdf'
    try:
        if not target.exists():
            data = fetch(url)
            if not data.startswith(b'%PDF'):
                raise ValueError('Source did not return a PDF')
            target.write_bytes(data)
        with pymupdf.open(target) as document:
            pages = len(document)
            text = '\n\n'.join(f'=== PDF PAGE {index + 1} ===\n' + page.get_text(sort=True)
                                for index, page in enumerate(document))
            (ROOT / '02_extractions' / f'{identifier}.txt').write_text(text, encoding='utf-8')
        if bib_url:
            bib_dir = ROOT / '01_sources/bibliography'
            bib_dir.mkdir(exist_ok=True)
            bib_file = bib_dir / f'{identifier}.bib'
            if not bib_file.exists():
                bib_file.write_bytes(fetch(bib_url))
        return {'id': identifier, 'url': url, 'bib_url': bib_url, 'pages': pages,
                'sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                'status': 'Archived and extracted; reading depth recorded separately'}
    except Exception as error:
        return {'id': identifier, 'url': url, 'status': 'failed', 'error': f'{type(error).__name__}: {error}'}


def main():
    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(one, SOURCES.items()))
    (ROOT / '07_logs/part_18_source_acquisition.json').write_text(json.dumps({
        'checked_utc': datetime.now(timezone.utc).isoformat(), 'sources': results}, indent=2), encoding='utf-8')
    print(json.dumps(results, indent=2))
    if any(row['status'] == 'failed' for row in results):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
