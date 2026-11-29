"""Workspace paths and JSONL utilities. No reference data is loaded here."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_ROOT = ROOT.parent

SPLITS = {'train': 'train', 'public': 'public_test', 'private': 'private_test_v2'}


def split_folder(split, data_root=DATA_ROOT):
    """Resolve supported inference splits without using business identifiers."""
    if split not in SPLITS:
        raise ValueError(f'Unknown split: {split}')
    return Path(data_root) / SPLITS[split]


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


def shops(splits=None, data_root=DATA_ROOT):
    for split in (splits if splits is not None else SPLITS):
        folder = split_folder(split, data_root)
        if not (folder / 'data').is_dir():
            continue
        for path in sorted((folder / 'data').iterdir()):
            if path.is_dir():
                yield folder.name, path
