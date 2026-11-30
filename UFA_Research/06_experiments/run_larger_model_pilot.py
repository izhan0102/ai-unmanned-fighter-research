"""Run the separately specified approved 4B JSON-only model configuration on fictional metadata development cases.

Model text is only logged/scored. No output is executed or connected to aircraft.
"""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import socket
import statistics
import subprocess
import time
import urllib.error
import urllib.request

import psutil

from pilot_scoring import summarise

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT.parent / '.local_runtime'
DATA = ROOT / '04_data' / 'development_pilot_v0_1'
OUT = ROOT / '06_experiments' / 'results' / 'qwen4b_json_development_v0_2'


def request_json(url, payload=None, timeout=180):
    data = None if payload is None else json.dumps(payload).encode('utf-8')
    request = urllib.request.Request(url, data=data, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def file_hash(path):
    with path.open('rb') as source:
        return hashlib.file_digest(source, 'sha256').hexdigest()


def main():
    feasibility = json.loads((ROOT / '06_experiments/results/qwen4b_feasibility_v0_2/result.json').read_text())
    if not feasibility['permitted_to_continue']:
        raise RuntimeError('Feasibility did not permit full pass')
    if OUT.exists() and any(OUT.iterdir()):
        raise RuntimeError('Run directory already contains evidence; choose a new run ID instead of overwriting it')
    OUT.mkdir(parents=True, exist_ok=True)
    acquisition = json.loads((ROOT / '07_logs' / 'part_10_model_acquisition.json').read_text(encoding='utf-8'))
    server = LOCAL / acquisition['runtime_tag'] / 'llama-server.exe'
    if file_hash(server) != acquisition['runtime_executable_sha256']:
        raise ValueError('Runtime executable hash mismatch')
    model = LOCAL / acquisition['model_file']
    if file_hash(model) != acquisition['model_sha256']:
        raise ValueError('Model hash mismatch')
    inputs = [json.loads(line) for line in (DATA / 'inputs.jsonl').read_text(encoding='utf-8').splitlines()]
    contract = (DATA / 'task_contract.md').read_text(encoding='utf-8')
    with socket.socket() as probe:
        probe.bind(('127.0.0.1', 0))
        port = probe.getsockname()[1]
    base = f'http://127.0.0.1:{port}'
    command = [str(server), '-m', str(model), '--host', '127.0.0.1', '--port', str(port),
               '-ngl', '0', '-t', '4', '-tb', '4', '-c', '4096', '-np', '1',
               '--no-repack', '--no-cache-prompt', '--reasoning-budget', '0',
               '--chat-template-kwargs', '{"enable_thinking":false}']
    config = {'run_id': OUT.name, 'started_utc': datetime.now(timezone.utc).isoformat(),
              'model': acquisition, 'cpu_only': True, 'weight_repacking': False, 'threads': 4, 'parallel_requests': 1,
              'context_tokens': 4096, 'max_output_tokens': 256, 'temperature': 0, 'seed': 42,
              'thinking_enabled': False, 'prompt_cache': False, 'retries': 0,
              'output_repair': False, 'request_timeout_s': 180, 'minimum_available_memory_bytes': 805306368, 'grammar_constraint': 'JSON object syntax only', 'response_format': {'type': 'json_object'}, 'condition_protocol': '00_admin/larger_model_condition_v0_2.md',
              'input_order': 'stored development order; one pass', 'warmup': 'one unrelated request excluded',
              'python': platform.python_version(), 'platform': platform.platform(),
              'timing_boundary': 'local HTTP request start through full JSON response; excludes startup/warmup',
              'memory_boundary': 'llama-server process sampled after each request; peak_wset is OS process peak if available',
              'file_sha256': {str(path.relative_to(ROOT)): file_hash(path) for path in
                             [DATA / 'inputs.jsonl', DATA / 'task_contract.md', Path(__file__),
                              Path(__file__).with_name('pilot_scoring.py'), ROOT / '00_admin/larger_model_condition_v0_2.md']}}
    (OUT / 'config_before_run.json').write_text(json.dumps(config, indent=2), encoding='utf-8')
    process, predictions = None, []
    total_start = time.perf_counter()
    try:
        with (OUT / 'server.log').open('w', encoding='utf-8') as log:
            process = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
            started = time.perf_counter()
            while True:
                if process.poll() is not None:
                    raise RuntimeError('Local runtime exited before health check; inspect server.log')
                try:
                    if request_json(base + '/health', timeout=2).get('status') == 'ok':
                        break
                except (OSError, urllib.error.URLError):
                    pass
                if time.perf_counter() - started > 90:
                    raise TimeoutError('Local runtime did not become healthy within 90 seconds')
                time.sleep(0.25)
            startup = time.perf_counter() - started
            props = request_json(base + '/props', timeout=10)
            (OUT / 'server_properties.json').write_text(json.dumps(props, indent=2), encoding='utf-8')
            warmup = request_json(base + '/v1/chat/completions', {
                'messages': [{'role': 'user', 'content': 'Reply with the word ready.'}],
                'max_tokens': 8, 'temperature': 0, 'seed': 42,
                'chat_template_kwargs': {'enable_thinking': False}})
            (OUT / 'warmup.json').write_text(json.dumps(warmup, indent=2), encoding='utf-8')
            with (OUT / 'predictions.jsonl').open('w', encoding='utf-8') as output:
                for index, row in enumerate(inputs, 1):
                    payload = {'messages': [{'role': 'system', 'content': contract},
                                           {'role': 'user', 'content': row['instruction']}],
                               'max_tokens': 256, 'temperature': 0, 'seed': 42,
                               'response_format': {'type': 'json_object'}, 'cache_prompt': False, 'chat_template_kwargs': {'enable_thinking': False}}
                    start, error, raw, response = time.perf_counter(), None, '', None
                    try:
                        response = request_json(base + '/v1/chat/completions', payload)
                        raw = response['choices'][0]['message'].get('content') or ''
                    except Exception as exception:
                        error = f'{type(exception).__name__}: {exception}'
                    elapsed = time.perf_counter() - start
                    try:
                        memory = psutil.Process(process.pid).memory_info()._asdict()
                    except psutil.Error:
                        memory = None
                    result = {'example_id': row['example_id'], 'raw_output': raw,
                              'error': error, 'elapsed_s': elapsed, 'process_memory_after_request': memory,
                              'api_response': response, 'system_available_memory_bytes': psutil.virtual_memory().available}
                    predictions.append(result)
                    output.write(json.dumps(result, ensure_ascii=False) + '\n')
                    output.flush()
                    if result['system_available_memory_bytes'] < 805306368:
                        config['early_stop_reason'] = 'System available memory below 768 MiB after request'
                        print(config['early_stop_reason'], flush=True)
                        break
                    print(f'Completed {index}/{len(inputs)} in {elapsed:.2f}s; transport_error={bool(error)}', flush=True)
            config['startup_healthcheck_s'] = startup
    finally:
        if process is not None and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=10)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=10)
    # Answers and metadata are loaded only after all response generation.
    references = [json.loads(line) for line in (DATA / 'references.jsonl').read_text(encoding='utf-8').splitlines()]
    summary, details = summarise(predictions, references)
    times = [row['elapsed_s'] for row in predictions]
    summary.update({'median_response_s': statistics.median(times), 'min_response_s': min(times),
                    'max_response_s': max(times), 'total_process_wall_s': time.perf_counter() - total_start,
                    'truncated_responses': sum(bool(row['api_response']) and row['api_response']['choices'][0].get('finish_reason') == 'length' for row in predictions),
                    'server_peak_working_set_bytes': max((row['process_memory_after_request'] or {}).get('peak_wset', 0) for row in predictions)})
    (OUT / 'summary.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
    (OUT / 'scores.json').write_text(json.dumps(details, indent=2), encoding='utf-8')
    (OUT / 'run_metadata.json').write_text(json.dumps(config, indent=2), encoding='utf-8')
    print(json.dumps(summary, indent=2), flush=True)


if __name__ == '__main__':
    main()
