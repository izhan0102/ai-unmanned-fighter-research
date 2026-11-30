"""Acquire the approved pinned third-party 4B GGUF; keep weights outside Git."""
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import urllib.request
import shutil

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT.parent / '.local_runtime'


def digest(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def main():
    screened = json.loads((ROOT / '07_logs/part_09_larger_model_screening.json').read_text())
    candidate = screened['candidate_files'][0]
    revision, model_id = screened['candidate_revision'], screened['candidate_model_id']
    url = f"https://huggingface.co/{model_id}/resolve/{revision}/{candidate['rfilename']}"
    destination = LOCAL / candidate['rfilename']
    expected_sha, size = candidate['lfs']['sha256'], candidate['lfs']['size']
    if not (destination.exists() and destination.stat().st_size == size and digest(destination) == expected_sha):
        partial = destination.with_suffix('.gguf.partial')
        prefix_size = partial.stat().st_size if partial.exists() else 0
        if prefix_size > size:
            raise ValueError('Partial download exceeds published size')
        chunk_size = 64 * 1024 * 1024
        chunks = [(start, min(start + chunk_size, size) - 1)
                  for start in range(prefix_size, size, chunk_size)]

        def fetch(bounds):
            start, end = bounds
            target = LOCAL / f'{destination.name}.part-{start}-{end}'
            if target.exists() and target.stat().st_size == end - start + 1:
                return target
            request = urllib.request.Request(url + f'?download=true&part={start}',
                                             headers={'Range': f'bytes={start}-{end}'})
            with urllib.request.urlopen(request, timeout=60) as response, target.open('wb') as output:
                if response.status != 206 or response.headers.get('Content-Range') != f'bytes {start}-{end}/{size}':
                    raise ValueError('Server did not return the requested pinned byte range')
                while block := response.read(1024 * 1024):
                    output.write(block)
            if target.stat().st_size != end - start + 1:
                raise ValueError('Incomplete model byte range')
            return target

        with ThreadPoolExecutor(max_workers=6) as pool:
            futures = [pool.submit(fetch, bounds) for bounds in chunks]
            for index, future in enumerate(as_completed(futures), 1):
                future.result()
                print(f'Completed range {index}/{len(chunks)}', flush=True)
        assembled = destination.with_suffix('.gguf.assembling')
        with assembled.open('wb') as output:
            if partial.exists():
                with partial.open('rb') as source:
                    shutil.copyfileobj(source, output)
            for start, end in chunks:
                with (LOCAL / f'{destination.name}.part-{start}-{end}').open('rb') as source:
                    shutil.copyfileobj(source, output)
        if assembled.stat().st_size != size or digest(assembled) != expected_sha:
            raise ValueError('Downloaded model size/checksum mismatch; not using artifact')
        assembled.replace(destination)
    previous = json.loads((ROOT / '07_logs/part_06_runtime_acquisition.json').read_text())
    metadata = {key: value for key, value in previous.items() if key.startswith('runtime_')}
    server = LOCAL / metadata['runtime_tag'] / 'llama-server.exe'
    metadata.update({'acquired_utc': datetime.now(timezone.utc).isoformat(), 'model_id': model_id,
                     'upstream_model': screened['upstream_model'], 'model_revision': revision,
                     'model_file': destination.name, 'model_url': url, 'model_sha256': expected_sha,
                     'model_bytes': size, 'quantisation': 'Q4_K_M; third-party bartowski artifact',
                     'upstream_license': 'Apache-2.0 per upstream model card; no relicensing implied',
                     'runtime_executable_sha256': digest(server),
                     'verification': 'Local file matches published pinned Hugging Face LFS SHA-256 and size',
                     'download_method': 'Resumed initial prefix and six parallel HTTP byte-range workers; assembled full file verified',
                     'storage': 'Local .local_runtime; weights and binaries excluded from Git'})
    (ROOT / '07_logs/part_10_model_acquisition.json').write_text(json.dumps(metadata, indent=2), encoding='utf-8')
    print(json.dumps(metadata, indent=2), flush=True)


if __name__ == '__main__':
    main()
