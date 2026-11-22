#!/usr/bin/env python3
"""Standalone cloud runner. Only prompt files are needed; never loads raw data.

python remote_runner.py in_dir out.jsonl --concurrency 64
Transport preference: openai, aiohttp, httpx. No package installation is needed.
"""
from __future__ import annotations

TIMEOUT = float(__import__("os").environ.get("RUNNER_TIMEOUT", "1800"))
import argparse
import asyncio
import json
import os
from pathlib import Path
import time


def read_records(path):
    with Path(path).open(encoding='utf-8') as stream:
        return [json.loads(line) for line in stream if line.strip()]


def repair_output(path):
    """Discard a partial last write after interruption; reject interior corruption."""
    path = Path(path)
    if not path.exists():
        return set()
    seen = set()
    with path.open('rb+') as stream:
        while True:
            position = stream.tell()
            line = stream.readline()
            if not line:
                break
            try:
                row = json.loads(line)
                if not isinstance(row.get('choices'), list) or not all(isinstance(c, str) for c in row['choices']):
                    raise ValueError('invalid choices')
                if row['id'] in seen:
                    raise ValueError(f'duplicate output ID: {row["id"]}')
            except (ValueError, KeyError, UnicodeDecodeError):
                if not line.endswith(b'\n') and not stream.read(1):
                    stream.truncate(position)
                    break
                raise
            seen.add(row['id'])
            if not line.endswith(b'\n'):
                stream.seek(0, 2)
                stream.write(b'\n')
                break
    return seen


class Transport:
    def __init__(self, base_url, model):
        self.base_url, self.model = base_url.rstrip('/'), model
        try:
            from openai import AsyncOpenAI
        except ImportError:
            try:
                import aiohttp
            except ImportError:
                import httpx
                self.kind = 'httpx'
                self.client = httpx.AsyncClient(timeout=TIMEOUT)
            else:
                self.kind = 'aiohttp'
                self.client = aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=TIMEOUT))
        else:
            self.kind = 'openai'
            self.client = AsyncOpenAI(base_url=self.base_url, api_key='EMPTY', timeout=TIMEOUT, max_retries=0)

    async def __call__(self, request):
        options = {key: request[key] for key in ('messages', 'temperature', 'max_tokens', 'n')}
        if self.kind == 'openai':
            result = await self.client.chat.completions.create(
                model=self.model, **options, extra_body=request.get('extra', {}))
            return result.model_dump()
        payload = dict(request.get('extra', {}), model=self.model, **options)
        url = self.base_url + '/chat/completions'
        if self.kind == 'aiohttp':
            async with self.client.post(url, json=payload) as response:
                response.raise_for_status()
                return await response.json()
        response = await self.client.post(url, json=payload)
        response.raise_for_status()
        return response.json()

    async def close(self):
        if self.kind == 'httpx':
            await self.client.aclose()
        else:
            await self.client.close()


async def run_batch(in_dir, out_path, concurrency=64, retries=3, *, complete=None,
                    progress_interval=30, retry_delay=1, base_url='http://localhost:8000/v1',
                    model='qwen3-14b'):
    """Inject an async complete(request) for offline tests. Failed IDs remain retryable."""
    if concurrency < 1 or retries < 0:
        raise ValueError('concurrency must be positive and retries nonnegative')
    folder, output = Path(in_dir), Path(out_path)
    contexts = {row['id']: row['messages'] for row in read_records(folder / 'contexts.jsonl')}
    requests = read_records(folder / 'requests.jsonl')
    ids = [row['id'] for row in requests]
    if len(set(ids)) != len(ids):
        raise ValueError('duplicate request IDs')
    output.parent.mkdir(parents=True, exist_ok=True)
    seen = repair_output(output)
    pending = [row for row in requests if row['id'] not in seen]
    state = dict(total=len(requests), resumed=len(set(ids) & seen), completed=0, failed=0)
    progress = output.with_name('progress.log')
    errors = output.with_name(output.stem + '_errors.jsonl')
    started = time.monotonic()

    def log_progress(finished=False):
        elapsed = time.monotonic() - started
        rate = state['completed'] / elapsed if elapsed else 0
        remaining = len(pending) - state['completed'] - state['failed']
        eta = remaining / rate if rate else None
        line = dict(state, finished=finished, remaining=remaining,
                    elapsed_s=round(elapsed, 2), eta_s=round(eta, 2) if eta is not None else None)
        with progress.open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(line) + '\n')
        print(json.dumps(line), flush=True)

    async def reporter():
        while True:
            await asyncio.sleep(progress_interval)
            log_progress()

    log_progress()
    if not pending:
        log_progress(finished=True)
        return state
    transport = None
    if complete is None:
        transport = Transport(base_url, model)
        complete = transport
    queue = asyncio.Queue()
    for row in pending:
        queue.put_nowait(row)
    ticker = asyncio.create_task(reporter())
    try:
        with output.open('a', encoding='utf-8') as sink:
            async def worker():
                while not queue.empty():
                    row = queue.get_nowait()
                    request = dict(row)
                    prefix = contexts[row['context_id']] if row.get('context_id') else []
                    request['messages'] = prefix + row['messages']
                    for attempt in range(retries + 1):
                        try:
                            result = await complete(request)
                            choices = sorted(result['choices'], key=lambda item: item.get('index', 0))
                            texts = [choice['message']['content'] for choice in choices]
                            if len(texts) != row['n'] or not all(isinstance(t, str) and t.strip() for t in texts):
                                raise ValueError('missing or empty model choices')
                            record = dict(id=row['id'], choices=texts, usage=result.get('usage') or {})
                            reasoning = [choice['message'].get('reasoning_content') for choice in choices]
                            if any(value is not None for value in reasoning):
                                record['reasoning'] = reasoning
                            encoded = json.dumps(record, ensure_ascii=False, allow_nan=False) + '\n'
                        except Exception as exc:
                            if attempt < retries:
                                await asyncio.sleep(min(30, retry_delay * 2 ** attempt))
                                continue
                            with errors.open('a', encoding='utf-8') as stream:
                                stream.write(json.dumps(dict(id=row['id'], exception_type=type(exc).__name__,
                                                             exception=str(exc), attempts=attempt + 1)) + '\n')
                            state['failed'] += 1
                        else:
                            # No await between writes: complete JSONL records cannot interleave.
                            sink.write(encoded)
                            sink.flush()
                            state['completed'] += 1
                        break
            await asyncio.gather(*(worker() for _ in range(min(concurrency, len(pending)))))
    finally:
        ticker.cancel()
        await asyncio.gather(ticker, return_exceptions=True)
        if transport:
            await transport.close()
        log_progress(finished=True)
    return state


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('in_dir', type=Path)
    parser.add_argument('out', type=Path)
    parser.add_argument('--concurrency', type=int, default=64)
    parser.add_argument('--retries', type=int, default=3)
    parser.add_argument('--base-url', default=os.environ.get('VLLM_BASE_URL', 'http://localhost:8000/v1'))
    parser.add_argument('--model', default='qwen3-14b')
    args = parser.parse_args()
    state = asyncio.run(run_batch(args.in_dir, args.out, args.concurrency, args.retries,
                                  base_url=args.base_url, model=args.model))
    raise SystemExit(1 if state['failed'] else 0)


if __name__ == '__main__':
    main()
