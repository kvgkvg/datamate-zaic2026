"""Workspace paths and JSONL utilities. No reference data is loaded here."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = ROOT.parent


def read_jsonl(path):
    records = {}
    with Path(path).open(encoding='utf-8-sig') as stream:
        for number, line in enumerate(stream, 1):
            if line.strip():
                item = json.loads(line)
                if item['id'] in records:
                    raise ValueError(f'{path}:{number}: duplicate id {item["id"]}')
                records[item['id']] = item
    return records


def shops():
    for split in ('train', 'public_test'):
        for path in sorted((DATA_ROOT / split / 'data').iterdir()):
            if path.is_dir():
                yield split, path
