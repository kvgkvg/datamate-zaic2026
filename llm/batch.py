"""Prepare compact batches; explicitly push, launch, and collect without polling."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import shlex

from scripts.common import ROOT, read_jsonl

DEFAULT_REMOTE = '/marimo/work/pot_baseline'


def write_jsonl(path, records):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8') as stream:
        for record in records:
            stream.write(json.dumps(record, ensure_ascii=False, allow_nan=False) + '\n')


def prepare(requests_jsonl, in_dir=None, contexts_jsonl=None):
    """Normalize requests and intern shared messages into contexts.jsonl.

    An existing context_id is resolved from the supplied file or the sibling
    contexts.jsonl. Otherwise all messages except the final question are shared.
    Contexts contain {id, messages}; requests contain generation options + ID.
    Returns the upload directory, containing only requests and contexts.
    """
    source = Path(requests_jsonl)
    destination = Path(in_dir) if in_dir else source.parent / 'batch'
    contexts_path = Path(contexts_jsonl) if contexts_jsonl else source.with_name('contexts.jsonl')
    existing = read_jsonl(contexts_path) if contexts_path.exists() else {}
    contexts, requests = {}, []
    for row in read_jsonl(source).values():
        messages = row['messages']
        prefix = []
        if row.get('context_id'):
            prefix = existing[row['context_id']]['messages']
        elif len(messages) > 1:
            prefix, messages = messages[:-1], messages[-1:]
        if not isinstance(messages, list) or not messages:
            raise ValueError(f'{row["id"]}: messages must be a nonempty list')
        request = {key: row.get(key, default) for key, default in (
            ('id', None), ('temperature', 0), ('max_tokens', 2048), ('n', 1), ('extra', {}))}
        request['messages'] = messages
        if prefix:
            digest = hashlib.sha256(json.dumps(prefix, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
            contexts[digest] = {'id': digest, 'messages': prefix}
            request['context_id'] = digest
        requests.append(request)
    destination.mkdir(parents=True, exist_ok=True)
    # Never upload arbitrary siblings (e.g. raw data, traces or caches).
    unexpected = {p.name for p in destination.iterdir()} - {'requests.jsonl', 'contexts.jsonl'}
    if unexpected:
        raise ValueError(f'Batch directory contains unrelated files: {sorted(unexpected)}')
    write_jsonl(destination / 'requests.jsonl', requests)
    write_jsonl(destination / 'contexts.jsonl', contexts.values())
    return destination


def push_batch(in_dir, remote_dir=DEFAULT_REMOTE):
    from scripts import cloud
    folder = Path(in_dir).resolve()
    if {p.name for p in folder.iterdir()} != {'requests.jsonl', 'contexts.jsonl'}:
        raise ValueError('Upload directory must contain only requests.jsonl and contexts.jsonl')
    cloud.push(str(ROOT / 'llm/remote_runner.py'), remote_dir)
    cloud.push(str(folder), remote_dir)
    return f'{remote_dir}/{folder.name}'


def launch(remote_in, remote_out, concurrency=64):
    from scripts import cloud
    if concurrency < 1:
        raise ValueError('concurrency must be positive')
    runner = str(Path(remote_in).parent / 'remote_runner.py')
    log = str(Path(remote_out).with_name('runner.log'))
    command = (f'nohup python {shlex.quote(runner)} {shlex.quote(remote_in)} '
               f'{shlex.quote(remote_out)} --concurrency {concurrency} '
               f'> {shlex.quote(log)} 2>&1 < /dev/null & echo $!')
    cloud.sh(command)


def run_cloud_batch(requests_jsonl, out_jsonl, remote_dir=DEFAULT_REMOTE, concurrency=64):
    """Upload prompts, start detached generation, and return job paths immediately."""
    folder = prepare(requests_jsonl)
    remote_in = push_batch(folder, remote_dir)
    remote_out = f'{remote_dir}/{Path(out_jsonl).name}'
    launch(remote_in, remote_out, concurrency)
    job = dict(remote_in=remote_in, remote_out=remote_out, local_out=str(out_jsonl))
    Path(out_jsonl).parent.mkdir(parents=True, exist_ok=True)
    Path(out_jsonl).with_suffix('.job.json').write_text(json.dumps(job, indent=2) + '\n')
    return job


def collect(remote_path, local_path):
    from scripts import cloud
    return cloud.pull(str(remote_path), str(local_path))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    prep = sub.add_parser('prepare')
    prep.add_argument('requests', type=Path)
    prep.add_argument('--in-dir', type=Path)
    push = sub.add_parser('push')
    push.add_argument('in_dir', type=Path)
    push.add_argument('--remote-dir', default=DEFAULT_REMOTE)
    start = sub.add_parser('launch')
    start.add_argument('remote_in')
    start.add_argument('remote_out')
    start.add_argument('--concurrency', type=int, default=64)
    pull = sub.add_parser('collect')
    pull.add_argument('remote_path')
    pull.add_argument('local_path', type=Path)
    run = sub.add_parser('run')
    run.add_argument('requests', type=Path)
    run.add_argument('out', type=Path)
    run.add_argument('--remote-dir', default=DEFAULT_REMOTE)
    run.add_argument('--concurrency', type=int, default=64)
    args = parser.parse_args()
    if args.action == 'prepare':
        print(prepare(args.requests, args.in_dir))
    elif args.action == 'push':
        print(push_batch(args.in_dir, args.remote_dir))
    elif args.action == 'launch':
        launch(args.remote_in, args.remote_out, args.concurrency)
    elif args.action == 'collect':
        collect(args.remote_path, args.local_path)
    else:
        print(json.dumps(run_cloud_batch(args.requests, args.out, args.remote_dir, args.concurrency)))


if __name__ == '__main__':
    main()
