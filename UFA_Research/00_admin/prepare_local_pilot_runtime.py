"""Acquire pinned official CPU runtime/model files without global installation.

Large binaries remain local; source URLs, hashes and licence metadata are archived.
"""
import hashlib
import json
from pathlib import Path
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT.parent / '.local_runtime'
TAG = 'b12864'
MODEL_ID = 'Qwen/Qwen3-0.6B-GGUF'
REVISION = '23749fefcc72300e3a2ad315e1317431b06b590a'
MODEL_FILE = 'Qwen3-0.6B-Q8_0.gguf'
HEADERS = {'User-Agent': 'Independent research pilot'}


def get_json(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=30) as response:
        return json.load(response)


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def download(url, path, expected_sha, expected_size):
    if path.exists() and path.stat().st_size == expected_size and digest(path) == expected_sha:
        return
    partial = path.with_suffix(path.suffix + '.partial')
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS), timeout=60) as response:
        with partial.open('wb') as output:
            while block := response.read(1024 * 1024):
                output.write(block)
    if partial.stat().st_size != expected_size or digest(partial) != expected_sha:
        raise ValueError(f'Download integrity mismatch: {path.name}')
    partial.replace(path)


def main():
    LOCAL.mkdir(exist_ok=True)
    release = get_json(f'https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/{TAG}')
    asset = next(a for a in release['assets'] if a['name'] == f'llama-{TAG}-bin-win-cpu-x64.zip')
    asset_sha = asset.get('digest', '').removeprefix('sha256:')
    if len(asset_sha) != 64:
        raise ValueError('Official runtime asset has no SHA-256 digest')
    model = get_json(f'https://huggingface.co/api/models/{MODEL_ID}/revision/{REVISION}?blobs=true')
    model_meta = next(a for a in model['siblings'] if a['rfilename'] == MODEL_FILE)
    model_sha = model_meta['lfs']['sha256']
    runtime_zip = LOCAL / asset['name']
    model_path = LOCAL / MODEL_FILE
    model_url = f'https://huggingface.co/{MODEL_ID}/resolve/{REVISION}/{MODEL_FILE}'
    print('Downloading pinned official CPU runtime and Q8 model...', flush=True)
    download(asset['browser_download_url'], runtime_zip, asset_sha, asset['size'])
    runtime_dir = LOCAL / TAG
    runtime_dir.mkdir(exist_ok=True)
    with zipfile.ZipFile(runtime_zip) as archive:
        for member in archive.infolist():
            target = (runtime_dir / member.filename).resolve()
            if not target.is_relative_to(runtime_dir.resolve()):
                raise ValueError('Unsafe ZIP member path')
        archive.extractall(runtime_dir)
    download(model_url, model_path, model_sha, model_meta['lfs']['size'])
    metadata = {
        'runtime_tag': TAG, 'runtime_published_at': release['published_at'],
        'runtime_url': asset['browser_download_url'], 'runtime_zip_sha256': asset_sha,
        'runtime_bytes': asset['size'], 'runtime_source_license': 'MIT; official project repository',
        'model_id': MODEL_ID, 'model_revision': REVISION, 'model_file': MODEL_FILE,
        'model_url': model_url, 'model_sha256': model_sha, 'model_bytes': model_path.stat().st_size,
        'model_card_license': model.get('cardData', {}).get('license'),
        'storage': 'Local .local_runtime directory; binaries/weights excluded from Git',
        'verification': 'Matched official asset digest and model LFS SHA-256; not a model-quality assessment',
    }
    (ROOT / '07_logs' / 'part_06_runtime_acquisition.json').write_text(
        json.dumps(metadata, indent=2), encoding='utf-8')
    print(json.dumps(metadata, indent=2), flush=True)


if __name__ == '__main__':
    main()
