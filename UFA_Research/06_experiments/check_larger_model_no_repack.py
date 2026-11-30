"""One unrelated local feasibility request; no task examples or reference labels."""
from datetime import datetime, timezone
import json
from pathlib import Path
import socket
import subprocess
import time
import urllib.error

import psutil
from run_json_model_pilot import file_hash, request_json

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT.parent / '.local_runtime'
OUT = ROOT / '06_experiments/results/qwen4b_feasibility_v0_2'


def main():
    if OUT.exists():
        raise RuntimeError('Feasibility attempt exists; use a new version')
    model_info = json.loads((ROOT / '07_logs/part_10_model_acquisition.json').read_text())
    model = LOCAL / model_info['model_file']
    server = LOCAL / model_info['runtime_tag'] / 'llama-server.exe'
    assert file_hash(model) == model_info['model_sha256']
    assert file_hash(server) == model_info['runtime_executable_sha256']
    OUT.mkdir(parents=True)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1', 0))
        port = sock.getsockname()[1]
    base = f'http://127.0.0.1:{port}'
    command = [str(server), '-m', str(model), '--host', '127.0.0.1', '--port', str(port),
               '-ngl', '0', '-t', '4', '-tb', '4', '-c', '4096', '-np', '1',
               '--no-repack', '--no-cache-prompt', '--reasoning-budget', '0',
               '--chat-template-kwargs', '{"enable_thinking":false}']
    config = {'started_utc': datetime.now(timezone.utc).isoformat(), 'model': model_info,
              'command': command, 'prompt': 'Reply with the word ready.', 'max_output_tokens': 8,
              'temperature': 0, 'seed': 42, 'request_timeout_s': 180,
              'minimum_available_memory_after_bytes': 1073741824,
              'memory_before': psutil.virtual_memory()._asdict(),
              'source_hashes': {str(p.relative_to(ROOT)): file_hash(p) for p in [
                  Path(__file__), ROOT / '00_admin/larger_model_condition_v0_2.md',
                  Path(__file__).with_name('run_json_model_pilot.py')]}}
    (OUT / 'config_before_run.json').write_text(json.dumps(config, indent=2), encoding='utf-8')
    process, result = None, {'permitted_to_continue': False, 'task_examples_used': 0}
    try:
        with (OUT / 'server.log').open('w', encoding='utf-8') as log:
            process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            started = time.perf_counter()
            while True:
                if process.poll() is not None:
                    raise RuntimeError('Runtime exited before healthy')
                try:
                    if request_json(base + '/health', timeout=2).get('status') == 'ok':
                        break
                except (OSError, urllib.error.URLError):
                    pass
                if time.perf_counter() - started > 180:
                    raise TimeoutError('Feasibility startup exceeded 180 seconds')
                time.sleep(.25)
            result['startup_s'] = time.perf_counter() - started
            result['server_properties'] = request_json(base + '/props', timeout=10)
            started = time.perf_counter()
            result['response'] = request_json(base + '/v1/chat/completions', {
                'messages': [{'role': 'user', 'content': config['prompt']}], 'max_tokens': 8,
                'temperature': 0, 'seed': 42, 'chat_template_kwargs': {'enable_thinking': False}}, timeout=180)
            result['response_s'] = time.perf_counter() - started
            result['process_memory'] = psutil.Process(process.pid).memory_info()._asdict()
            result['memory_after'] = psutil.virtual_memory()._asdict()
            content = result['response']['choices'][0]['message'].get('content')
            result['permitted_to_continue'] = bool(content) and result['memory_after']['available'] >= 1073741824
    except Exception as error:
        result['error'] = f'{type(error).__name__}: {error}'
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
        (OUT / 'result.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    print(json.dumps({key: value for key, value in result.items() if key != 'server_properties'}, indent=2))
    return 0 if result['permitted_to_continue'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
