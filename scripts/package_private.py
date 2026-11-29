#!/usr/bin/env python3
"""Package only private inputs plus frozen train bank/calibration; optionally upload.

No LLM calls and no answer/reference files are needed. Uses stdlib only.
"""
import argparse
import json
from pathlib import Path
import sys
import tarfile
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.private_cloud import ROOT, OUT, INPUT_ASSET, assets, atomic_json, digest, upload
from scripts.common import split_folder, read_jsonl


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=split_folder('private'))
    parser.add_argument('--bank', type=Path, default=ROOT / 'artifacts/exemplars/bank.jsonl')
    parser.add_argument('--calibration', type=Path, default=ROOT / 'artifacts/runs/train_r4x10/calib.json')
    parser.add_argument('--output', type=Path, default=OUT / INPUT_ASSET)
    parser.add_argument('--upload', action='store_true')
    args = parser.parse_args()
    calibration = json.loads(args.calibration.read_text())
    if calibration.get('split') != 'train':
        raise ValueError('Calibration must originate from train')
    bank = [json.loads(line) for line in args.bank.read_text().splitlines() if line.strip()]
    if not bank or any(row.get('split') != 'train' for row in bank):
        raise ValueError('A nonempty train exemplar bank is required')
    questions = read_jsonl(args.source / 'questions.jsonl')
    shops = sorted({q['business_id'] for q in questions.values()})
    if not questions or any(Path(s).name != s or not (args.source / 'data' / s).is_dir() for s in shops):
        raise ValueError('Invalid questions/shop directories')
    # Explicit root allowlist: never traverse the surrounding workspace.
    files = [(args.source / name, f'private_test_v2/{name}')
             for name in ('questions.jsonl', 'rulebook.md', 'calendar.csv')]
    for path in sorted((args.source / 'data').rglob('*')):
        if path.is_symlink():
            raise ValueError(f'Symlink not permitted: {path}')
        if path.is_file():
            files.append((path, 'private_test_v2/' + str(path.relative_to(args.source))))
    if args.source.is_symlink() or (args.source / 'data').is_symlink():
        raise ValueError('Symlink input root not permitted')
    files.extend([(args.bank, 'datamate/artifacts/private/inputs/bank.jsonl'),
                  (args.calibration, 'datamate/artifacts/private/inputs/calib.json'),
                  (ROOT.parent / 'tools/evaluator.py', 'tools/evaluator.py')])
    for path, _ in files:
        if path.is_symlink() or path.name in ('submission_gold.jsonl', 'answers.jsonl'):
            raise ValueError(f'Not an allowed input: {path}')
    manifest = dict(question_count=len(questions), shops=shops,
                    calibration=str(args.calibration.relative_to(ROOT)) if args.calibration.is_relative_to(ROOT) else str(args.calibration),
                    files={name: digest(path) for path, name in files})
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as directory:
        manifest_path = Path(directory) / 'manifest.json'
        atomic_json(manifest_path, manifest)
        tmp = args.output.with_suffix('.part')
        with tarfile.open(tmp, 'w:gz') as target:
            for path, name in files:
                target.add(path, arcname=name, recursive=False)
            target.add(manifest_path, arcname='datamate/artifacts/private/inputs/manifest.json')
        tmp.replace(args.output)
    print(json.dumps(dict(archive=str(args.output), bytes=args.output.stat().st_size,
                          sha256=digest(args.output), questions=len(questions), shops=len(shops)), indent=2))
    if args.upload:
        if args.output.name in {a['name'] for a in assets()}:
            raise ValueError('Asset already exists; reuse it or choose --output with a new unique basename')
        print(json.dumps(upload(args.output), indent=2))


if __name__ == '__main__':
    main()
