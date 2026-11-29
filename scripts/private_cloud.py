#!/usr/bin/env python3
"""Resumable private inference orchestrator. Cloud only, except --dry-run.

No model installation/startup. GH_TOKEN and a ready qwen3-14b vLLM are required.
Input and checkpoint assets live on release 454238327. See docs/PRIVATE_RUN.md.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from threading import Event
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import signal
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.parse
import urllib.request
import uuid

ROOT = Path(__file__).resolve().parents[1]
REPOSITORY = 'kvgkvg/datamate-zaic2026'
RELEASE = 454238327
API = f'https://api.github.com/repos/{REPOSITORY}'
OUT = ROOT / 'artifacts/private'
RUN = OUT / 'run'
INPUT_ASSET = 'private-inputs.tar.gz'
CHECKPOINT_PREFIX = 'private-checkpoint-'


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def source_hash(*, legacy_runner=None):
    h = hashlib.sha256()
    for package in ('canon', 'engine', 'io', 'llm', 'nlu', 'pipeline', 'scripts'):
        for path in sorted((ROOT / package).glob('*.py')):
            runner = path == ROOT / 'scripts/private_cloud.py'
            if runner and legacy_runner is None:
                continue
            h.update(str(path.relative_to(ROOT)).encode())
            h.update(legacy_runner if runner else path.read_bytes())
    return h.hexdigest()


def legacy_identity_matches(previous, identity):
    """Upgrade old checkpoints only if inputs and all retained code still match.

    Old hashes included the runner. Try its Git history against current pipeline
    code, so an already uploaded checkpoint can resume the first runner fix too.
    """
    if previous.get('input_manifest') != identity['input_manifest']:
        return False
    try:
        revisions = subprocess.check_output(
            ['git', 'log', '--format=%H', '--', 'scripts/private_cloud.py'],
            cwd=ROOT, stderr=subprocess.DEVNULL).decode().splitlines()
        for revision in revisions:
            runner = subprocess.check_output(
                ['git', 'show', f'{revision}:scripts/private_cloud.py'],
                cwd=ROOT, stderr=subprocess.DEVNULL)
            if previous.get('source_hash') == source_hash(legacy_runner=runner):
                return True
    except subprocess.CalledProcessError:
        pass
    return False


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')
    tmp.replace(path)


def request(url, *, accept='application/vnd.github+json', method='GET', data=None):
    return urllib.request.Request(url, data=data, method=method, headers={
        'Authorization': 'Bearer ' + os.environ['GH_TOKEN'], 'Accept': accept,
        'User-Agent': 'datamate-private', 'Content-Type': 'application/gzip'})


def assets():
    result = []
    for page in range(1, 100):
        with urllib.request.urlopen(request(
                f'{API}/releases/{RELEASE}/assets?per_page=100&page={page}'), timeout=60) as response:
            batch = json.load(response)
        result.extend(batch)
        if len(batch) < 100:
            return result
    raise RuntimeError('Too many release asset pages')


def upload(path):
    # Stream tarballs from disk: canonical artifacts can exceed the RAM budget.
    import http.client
    url = urllib.parse.urlsplit(f'https://uploads.github.com/repos/{REPOSITORY}/releases/{RELEASE}/assets?'
                                + urllib.parse.urlencode({'name': path.name}))
    for attempt in range(3):
        try:
            connection = http.client.HTTPSConnection(url.netloc, timeout=300)
            with path.open('rb') as stream:
                connection.request('POST', url.path + '?' + url.query, body=stream, headers={
                    'Authorization': 'Bearer ' + os.environ['GH_TOKEN'],
                    'User-Agent': 'datamate-private', 'Content-Type': 'application/gzip',
                    'Content-Length': str(path.stat().st_size)})
                response = connection.getresponse()
                body = response.read()
            connection.close()
            if response.status != 201:
                raise RuntimeError(f'Asset upload HTTP {response.status}: {body[:300]!r}')
            value = json.loads(body)
            return {k: value[k] for k in ('id', 'name', 'size', 'browser_download_url')}
        except Exception:
            # A lost success response may leave the unique asset already uploaded.
            try:
                matching = [a for a in assets() if a['name'] == path.name and a['size'] == path.stat().st_size]
            except Exception:
                matching = []
            if matching:
                return matching[0]
            if attempt == 2:
                raise
            time.sleep(5)


def download(asset, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix('.part')
    with urllib.request.urlopen(request(asset['url'], accept='application/octet-stream'), timeout=300) as response:
        with tmp.open('wb') as stream:
            while chunk := response.read(1024 * 1024):
                stream.write(chunk)
    if tmp.stat().st_size != asset['size']:
        raise ValueError('Incomplete asset download')
    tmp.replace(path)


def extract(path, destination, roots):
    """Accept only regular files/directories inside explicitly allowed roots."""
    with tarfile.open(path, 'r:gz') as archive:
        for member in archive.getmembers():
            name = Path(member.name)
            if (name.is_absolute() or '..' in name.parts or not name.parts
                    or name.parts[0] not in roots or not (member.isfile() or member.isdir())):
                raise ValueError(f'Unsafe archive member: {member.name}')
        archive.extractall(destination, filter='data')


def cloud_only():
    if ROOT != Path('/marimo/work/zaic/datamate'):
        raise SystemExit('Cloud execution requires /marimo/work/zaic/datamate; use --dry-run locally')


def steps(shops, canon_failed=()):
    for shop in shops:
        if shop in canon_failed:
            continue
        yield f'{shop}/inventory', ['--worker', 'inventory', '--shop', shop]
        for phase in ('A', 'B', 'C', 'F'):
            yield f'{shop}/{phase}', ['--worker', 'profile', '--shop', shop, '--phase', phase]
        yield f'{shop}/canon', ['--worker', 'canon', '--shop', shop]
    for phase in ('gen', 'exec', 'vote', 'submission'):
        yield phase, ['--worker', phase]


def worker(args):
    cloud_only()
    sys.path.insert(0, str(ROOT))
    from scripts.common import read_jsonl, split_folder
    source = split_folder('private')
    if args.worker == 'inventory':
        from scripts.inventory import build_inventory, compact_inventory
        atomic_json(OUT / 'inventory' / f'{args.shop}.json',
                    compact_inventory(build_inventory(source.name, source / 'data' / args.shop)))
    elif args.worker == 'profile':
        import asyncio
        from canon.profile import Profile, upgrade_sales
        from canon.profiler import prepare_stage, collect_stage, load_profile
        from canon.evidence import write_gate_report
        from scripts.inventory import load_inventory, read_shop
        from llm.remote_runner import run_batch
        path = OUT / 'profiles' / f'{args.shop}.json'
        profile = load_profile(path) if path.exists() else Profile(shop=args.shop)
        upgrade_sales(profile)
        inventory = load_inventory(OUT / 'inventory' / f'{args.shop}.json')
        directory = OUT / 'profiler' / args.shop / args.phase
        # Preserve prepared requests across interruptions, particularly the single repair round.
        if not (directory / 'prepared.json').exists():
            frames = None
            if args.phase in ('B', 'C', 'F'):
                max_rows = max(100, max((s.header_row or 1 for t in profile.tables for s in t.sources), default=1) + 5) if args.phase == 'F' else None
                frames = lambda shop: read_shop(source / 'data' / shop, max_rows=max_rows)
            reports = {args.shop: json.loads((OUT / 'profiles' / f'{args.shop}.report.json').read_text())} if args.phase == 'repair' else None
            prepare_stage(args.phase, {args.shop: inventory}, {args.shop: profile}, directory,
                          frames=frames, reports=reports)
            atomic_json(directory / 'prepared.json', {'ready': True})
        else:
            from llm.batch import prepare
            prepare(directory / 'requests.jsonl', directory / 'batch')
        state = asyncio.run(run_batch(directory / 'batch', directory / 'responses.jsonl',
                                      concurrency=args.concurrency,
                                      retries=3 if args.phase == 'repair' else 0, model='qwen3-14b'))
        if state['failed']:
            raise RuntimeError('Profiler requests failed; rerun to retry remaining IDs')
        # Do not recollect an already saved single repair if killed just before its marker.
        if args.phase == 'repair' and profile.repair_rounds:
            return
        updated = collect_stage(directory / 'requests.jsonl', directory / 'responses.jsonl',
                                {args.shop: profile}, {args.shop: inventory}, max_data_rows=None)
        if args.phase == 'F':
            write_gate_report(updated[args.shop], OUT / 'profiles' / f'{args.shop}.conventions.md')
        # Atomic save makes a mid-write checkpoint safely restartable.
        atomic_json(path, updated[args.shop].model_dump(mode='json'))
    elif args.worker == 'canon':
        from canon.run import main as canon_main
        base = ['--shops', args.shop, '--artifacts', str(OUT)]
        try:
            canon_main(['stage', 'build', *base])
        except SystemExit as exc:
            if exc.code in (None, 0):
                raise
            repair_args = argparse.Namespace(**vars(args))
            repair_args.worker, repair_args.phase = 'profile', 'repair'
            profile = json.loads((OUT / 'profiles' / f'{args.shop}.json').read_text())
            if not profile.get('repair_rounds'):
                try:
                    worker(repair_args)
                except RuntimeError as repair_exc:
                    # A failed repair request (e.g. prompt over context) must not stop the job.
                    record_canon_failure(args.shop, RuntimeError(f'{exc}; repair failed: {repair_exc}'))
                    return
            try:
                canon_main(['stage', 'build', *base])
            except SystemExit as exc:
                if exc.code in (None, 0):
                    raise
                record_canon_failure(args.shop, exc)
                return
        try:
            canon_main(['stage', 'validate', *base])
        except SystemExit as exc:
            if exc.code in (None, 0):
                raise
            record_canon_failure(args.shop, exc)
    elif args.worker in ('gen', 'exec', 'vote'):
        from pipeline.run import run
        from pipeline.common import write
        questions = read_jsonl(source / 'questions.jsonl')
        state = json.loads((OUT / 'state.json').read_text())
        failed = {**state.get('canon_failed', {}), **state.get('profile_failed', {})}
        questions = {qid: q for qid, q in questions.items() if q['business_id'] not in failed}
        data_root = source.parent
        if failed:
            data_root = OUT / 'pipeline-input'
            filtered = data_root / source.name
            filtered.mkdir(parents=True, exist_ok=True)
            write(filtered / 'questions.jsonl', list(questions.values()))
            for name in ('rulebook.md', 'calendar.csv'):
                shutil.copyfile(source / name, filtered / name)
        if not questions:
            RUN.mkdir(parents=True, exist_ok=True)
            name = {'gen': 'specs.jsonl', 'exec': 'exec.jsonl', 'vote': 'pred_private.jsonl'}[args.worker]
            write(RUN / name, [])
            return
        run(split='private', stage=args.worker, n=10, thinking='off', workers=1,
            concurrency=args.concurrency, max_tokens=2048, model='qwen3-14b',
            data_root=data_root,
            run_dir=RUN, canon_dir=OUT / 'canon', profile_dir=OUT / 'profiles',
            bank=OUT / 'inputs/bank.jsonl', calibration=OUT / 'inputs/calib.json')
        if args.worker != 'vote':
            rows = read_jsonl(RUN / ('specs.jsonl' if args.worker == 'gen' else 'exec.jsonl'))
            expected = set(questions)
            from collections import Counter
            counts = Counter(row['question_id'] for row in rows.values())
            if set(counts) != expected or any(n != 10 for n in counts.values()):
                raise ValueError('Expected exactly ten samples per private question')
    elif args.worker == 'submission':
        from pipeline.common import write
        predictions = read_jsonl(RUN / 'pred_private.jsonl')
        questions = read_jsonl(source / 'questions.jsonl')
        state = json.loads((OUT / 'state.json').read_text())
        failed = {**state.get('canon_failed', {}), **state.get('profile_failed', {})}
        predictions.update({qid: dict(id=qid, type='abstain') for qid, q in questions.items()
                            if q['business_id'] in failed})
        if set(predictions) != set(questions):
            raise ValueError('Incomplete prediction IDs')
        # Same official format as pred_public.jsonl, stripping internal evidence.
        rows = []
        for qid in questions:
            prediction = predictions[qid]
            kind = prediction['type']
            if kind not in ('number', 'percent', 'string', 'date', 'boolean', 'list', 'table', 'unanswerable', 'abstain'):
                raise ValueError(f'Invalid prediction type: {kind}')
            row = dict(id=qid, type=kind)
            if kind not in ('unanswerable', 'abstain'):
                row['answer'] = prediction['answer']
            rows.append(row)
        write(OUT / 'submission_private.jsonl', rows)
        write(ROOT / 'submission_private.jsonl', rows)


def record_canon_failure(shop, exc):
    path = OUT / 'state.json'
    state = json.loads(path.read_text())
    report = OUT / 'profiles' / f'{shop}.report.json'
    reason = str(exc)
    if report.exists():
        reason += ': ' + report.read_text().strip()
    state.setdefault('canon_failed', {})[shop] = dict(reason=reason)
    atomic_json(path, state)
    print(f'{shop}: canon_failed: {reason}', flush=True)


def profile_fallback(shop, reason, state):
    from canon.profile import Conventions
    from canon.profiler import load_profile
    from canon.evidence import write_gate_report
    path = OUT / 'profiles' / f'{shop}.json'
    profile = load_profile(path)
    profile.conventions = Conventions()
    profile.convention_decisions = []
    atomic_json(path, profile.model_dump(mode='json'))
    write_gate_report(profile, OUT / 'profiles' / f'{shop}.conventions.md')
    state.setdefault('F_fallback', {})[shop] = dict(reason=reason)


def run_stages(stages, args, complete, tick, workers=1):
    """Only the parent updates state; threads own isolated shop subprocesses."""
    stop = Event()

    def run_one(key, command):
        log_path = OUT / 'logs' / (key.replace('/', '_') + '.log')
        attempts = 2 if command[1] in ('inventory', 'profile') else 1
        for attempt in range(attempts):
            if stop.is_set():
                return 'Interrupted'
            process = None
            try:
                with log_path.open('a') as log:
                    log.write(f'Attempt {attempt + 1}/{attempts}\n')
                    log.flush()
                    process = subprocess.Popen(
                        [sys.executable, str(Path(__file__).resolve()), *command,
                         '--concurrency', str(args.concurrency)], cwd=ROOT,
                        stdout=log, stderr=subprocess.STDOUT, start_new_session=True)
                    while process.poll() is None:
                        if stop.wait(0.2):
                            return 'Interrupted'
                if not process.returncode:
                    return None
                reason = f'{key} failed ({process.returncode}); {log_path}: ' + log_path.read_text()[-2000:]
            except Exception as exc:
                reason = f'{key}: {type(exc).__name__}: {exc}'
            finally:
                if process is not None and process.poll() is None:
                    os.killpg(process.pid, signal.SIGTERM)
                    try:
                        process.wait(timeout=15)
                    except subprocess.TimeoutExpired:
                        os.killpg(process.pid, signal.SIGKILL)
                        process.wait()
            if stop.is_set():
                return reason
        return reason

    pool = ThreadPoolExecutor(max_workers=workers)
    try:
        pending = {pool.submit(run_one, key, command): key for key, command in stages}
        while pending:
            tick()
            done, _ = wait(pending, timeout=2, return_when=FIRST_COMPLETED)
            for future in done:
                complete(pending.pop(future), future.result())
    finally:
        stop.set()
        pool.shutdown(wait=True, cancel_futures=True)


def failed_summary(state, questions):
    from collections import Counter
    counts = Counter(q['business_id'] for q in questions.values())
    print(json.dumps({kind: [dict(shop=shop, question_count=counts[shop], **details)
          for shop, details in sorted(state.get(kind, {}).items())]
          for kind in ('canon_failed', 'profile_failed', 'F_fallback')}), flush=True)


def snapshot(kind):
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    archive = ROOT / 'artifacts' / f'{CHECKPOINT_PREFIX}{stamp}-{kind}-{uuid.uuid4().hex[:8]}.tar.gz'
    with tarfile.open(archive, 'w:gz') as target:
        # Parent holds completion markers stable throughout the snapshot. Live
        # JSONL files may end in a partial record; the existing runners repair
        # that tail. Incomplete canon stages rebuild on resume. Regenerate batch
        # files from the preserved requests rather than checkpointing them.
        target.add(OUT, arcname='private', filter=lambda info: None
                   if info.name.endswith('.tmp') or 'batch' in Path(info.name).parts else info)
    receipt = upload(archive)
    atomic_json(OUT / 'last_upload.json', receipt)
    print(json.dumps({'uploaded': receipt['name'], 'kind': kind}), flush=True)
    archive.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--input-asset', default=INPUT_ASSET)
    parser.add_argument('--resume', default='latest', help='latest, none, or checkpoint asset name')
    parser.add_argument('--checkpoint-minutes', type=float, default=20)
    parser.add_argument('--budget-minutes', type=float, default=50)
    parser.add_argument('--concurrency', type=int, default=32)
    parser.add_argument('--retry-canon-failed', action='store_true',
                        help='Retry failed canon shops on resume (preserving the single repair limit)')
    parser.add_argument('--worker', choices=['inventory', 'profile', 'canon', 'gen', 'exec', 'vote', 'submission'], help=argparse.SUPPRESS)
    parser.add_argument('--shop', help=argparse.SUPPRESS)
    parser.add_argument('--phase', help=argparse.SUPPRESS)
    args = parser.parse_args()
    if min(args.checkpoint_minutes, args.budget_minutes, args.concurrency) <= 0:
        parser.error('Timing and concurrency must be positive')
    if args.dry_run:
        print(json.dumps(dict(root=str(ROOT), input_asset=args.input_asset, resume=args.resume,
                             release=RELEASE, source_hash=source_hash(), model='qwen3-14b',
                             split='private', n=10, thinking='off', steps=list(steps(['<discovered-shop>'])),
                             checkpoint_minutes=args.checkpoint_minutes, budget_minutes=args.budget_minutes), indent=2))
        return
    cloud_only()
    if args.worker:
        worker(args)
        return
    if not os.environ.get('GH_TOKEN'):
        parser.error('GH_TOKEN is required')
    started = time.monotonic()
    listing = assets()
    inputs = next((a for a in listing if a['name'] == args.input_asset), None)
    if inputs is None:
        raise ValueError('Upload private input asset with scripts/package_private.py first')
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / 'inputs.tar.gz'
        download(inputs, path)
        extract(path, ROOT.parent, {'private_test_v2', 'datamate', 'tools'})
        checkpoints = [a for a in listing if a['name'].startswith(CHECKPOINT_PREFIX)]
        checkpoint = (max(checkpoints, key=lambda a: a['id']) if checkpoints else None) if args.resume == 'latest' else next((a for a in checkpoints if a['name'] == args.resume), None)
        if args.resume not in ('latest', 'none') and checkpoint is None:
            raise ValueError('Requested checkpoint asset not found')
        if checkpoint and args.resume != 'none' and not (OUT / 'state.json').exists():
            download(checkpoint, path)
            extract(path, ROOT / 'artifacts', {'private'})
    manifest = json.loads((OUT / 'inputs/manifest.json').read_text())
    for relative, expected_hash in manifest['files'].items():
        if digest(ROOT.parent / relative) != expected_hash:
            raise ValueError(f'Input checksum mismatch: {relative}')
    identity = dict(source_hash=source_hash(), input_manifest=digest(OUT / 'inputs/manifest.json'))
    state_path = OUT / 'state.json'
    state = json.loads(state_path.read_text()) if state_path.exists() else dict(identity=identity, completed=[])
    if state['identity'] != identity:
        if not legacy_identity_matches(state['identity'], identity):
            raise ValueError('Code or inputs changed; preserve old artifacts and use a fresh run')
        state['identity'] = identity
    if args.retry_canon_failed and state.get('canon_failed'):
        retry = {f'{shop}/canon' for shop in state['canon_failed']}
        state['completed'] = [key for key in state['completed']
                              if key not in retry | {'gen', 'exec', 'vote', 'submission'}]
        # Changed question sets cannot reuse pipeline samples or their input hash.
        if RUN.exists():
            RUN.rename(RUN.with_name(f'{RUN.name}-before-retry-{uuid.uuid4().hex[:8]}'))
        state['canon_failed'] = {}
    state.update(success=False, error=None)
    atomic_json(state_path, state)
    sys.path.insert(0, str(ROOT))
    from scripts.common import read_jsonl, split_folder
    source = split_folder('private')
    questions = read_jsonl(source / 'questions.jsonl')
    shops = sorted({q['business_id'] for q in questions.values()})
    if not questions or any(Path(s).name != s or not (source / 'data' / s).is_dir() for s in shops):
        raise ValueError('Invalid questions/shop directories')
    state.update(question_count=len(questions), shops=shops, calibration=manifest['calibration'])
    next_checkpoint = time.monotonic() + args.checkpoint_minutes * 60
    def interrupted(signum, frame):
        raise InterruptedError(f'Received signal {signum}; checkpointing before exit')
    signal.signal(signal.SIGTERM, interrupted)
    try:
        with urllib.request.urlopen('http://localhost:8000/v1/models', timeout=20) as response:
            models = json.load(response)
        if 'qwen3-14b' not in {m['id'] for m in models['data']}:
            raise ValueError('vLLM must expose qwen3-14b')
        (OUT / 'logs').mkdir(parents=True, exist_ok=True)
        def tick():
            nonlocal next_checkpoint
            if time.monotonic() - started >= args.budget_minutes * 60:
                raise TimeoutError('Budget reached; resume in next sandbox')
            if time.monotonic() >= next_checkpoint:
                snapshot('partial')
                next_checkpoint = time.monotonic() + args.checkpoint_minutes * 60

        def complete(key, reason):
            shop, _, phase = key.partition('/')
            if reason:
                if phase == 'F':
                    profile_fallback(shop, reason, state)
                elif phase in ('inventory', 'A', 'B', 'C'):
                    state.setdefault('profile_failed', {})[shop] = dict(reason=reason)
                else:
                    raise RuntimeError(reason)
            if phase == 'canon':
                state['canon_failed'] = json.loads(state_path.read_text()).get('canon_failed', {})
            state['completed'].append(key)
            atomic_json(state_path, state)

        # Each phase uses six independent shops; canon remains serial for RAM.
        for phase in ('inventory', 'A', 'B', 'C', 'F', 'canon', 'gen', 'exec', 'vote', 'submission'):
            failed = {**state.get('canon_failed', {}), **state.get('profile_failed', {})}
            stages = [(key, command) for key, command in steps(shops, failed)
                      if key.split('/')[-1] == phase and key not in state['completed']]
            state['active'] = [key for key, _ in stages]
            atomic_json(state_path, state)
            if phase == 'canon':
                # A canon worker can record failure in state.json. Merge it
                # before starting the next worker to avoid concurrent writes.
                for stage in stages:
                    run_stages([stage], args, complete, tick)
            else:
                run_stages(stages, args, complete, tick,
                           workers=6 if phase in ('inventory', 'A', 'B', 'C', 'F') else 1)
        state.update(success=True, active=None)
    except BaseException as exc:
        state['error'] = f'{type(exc).__name__}: {exc}'
        raise
    finally:
        atomic_json(state_path, state)
        failed_summary(state, questions)
        snapshot('final')


if __name__ == '__main__':
    main()
