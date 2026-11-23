"""Merge sample sets of several generation runs into one run dir (renumbering sample indices).

Usage: python scripts/merge_runs.py OUT RUN_A RUN_B [...]
Each RUN has specs.jsonl rows with id=json([qid, source, sample]) and a 'sample' field.
"""
import json, shutil, sys
from pathlib import Path

def main(out, *runs):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    offset = 0; n_total = 0
    with open(out / 'specs.jsonl', 'w') as f:
        for run in runs:
            rows = [json.loads(l) for l in open(Path(run) / 'specs.jsonl')]
            width = max(r['sample'] for r in rows) + 1
            for r in rows:
                qid, src, s = json.loads(r['id'])
                r['sample'] = s + offset
                r['id'] = json.dumps([qid, src, s + offset], ensure_ascii=False)
                f.write(json.dumps(r, ensure_ascii=False) + '\n')
            offset += width; n_total += len(rows)
    meta = json.load(open(Path(runs[0]) / 'run.json')); meta['n'] = offset; meta['merged_from'] = [str(r) for r in runs]
    (out / 'run.json').write_text(json.dumps(meta, indent=2) + '\n')
    for name in ('summaries.jsonl',):
        if (Path(runs[0]) / name).exists(): shutil.copyfile(Path(runs[0]) / name, out / name)
    print(f'merged {n_total} specs, n={offset} -> {out}')

if __name__ == '__main__':
    main(*sys.argv[1:])
