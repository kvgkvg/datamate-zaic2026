"""Fit per-output-type vote-share thresholds for PA, using train answers only."""
import argparse
import json
from pathlib import Path
from scripts.common import DATA_ROOT
from .common import read, write, train_data, evaluator
from .vote import decide


def apply(run_dir, calibration):
    folder = Path(run_dir)
    meta = json.loads((folder/'run.json').read_text())
    rows = read(folder/'pred.jsonl')
    predictions = []
    for row in rows:
        row['prediction'] = dict(id=row['id'],**decide(row,calibration))
        predictions.append(row['prediction'])
    write(folder/'pred.jsonl',rows)
    write(folder/f'pred_{meta["split"]}.jsonl',predictions)
    return predictions


def threshold_key(row, model='type'):
    key = row['candidate']['type']
    if model in ('type_provenance', 'type_provenance_entity'):
        key += '|derived=' + str(bool(row['features'].get('derived_dependency', False)))
    if model == 'type_provenance_entity':
        key += '|entity=' + ('exact' if row['features'].get('entity_confidence', 0) >= 1 else 'fuzzy')
    if model == 'type_quality':
        f = row['features']
        key += '|qty=' + str(f.get('qty_base_missing_ratio',0) > .1)
        key += '|parse=' + str(f.get('parse_failure_ratio',0) > 0)
        key += '|warnings=' + str(f.get('warning_count',0) > 0)
    if model == 'type_dependency':
        key += '|dependency=' + str(bool(row['features'].get('dependency_quality_failed',False)))
    if model == 'convention_dependency':
        key += '|convention=' + str(bool(row['features'].get('convention_dependency',False)))
    return key


def fit(rows, answers, score, model='type'):
    from collections import defaultdict
    groups = defaultdict(list)
    for row in rows: groups[threshold_key(row, model)].append(row)
    thresholds = {}
    for key, subset in sorted(groups.items()):
        # Each accepted candidate has a fixed signed reward; cumulative sums
        # avoid repeatedly invoking the official evaluator at every threshold.
        rewards = [(r['features']['vote_share'], score(decide(r, dict(default_threshold=0)), answers[r['id']]))
                   for r in subset]
        grid = sorted({0., 1.01, *(v for v, _ in rewards)})
        thresholds[key] = max(grid, key=lambda tau: (sum(v for share, v in rewards if share >= tau), tau))
    return dict(split='train', model=model, thresholds=thresholds, default_threshold=1.01)


def calibrate(run_dir, data_root=DATA_ROOT, out=None):
    folder = Path(run_dir)
    questions, answers = train_data(folder, data_root)
    rows = read(folder/'pred.jsonl')
    if len(rows) != len(questions) or {r['id'] for r in rows} != set(questions):
        raise ValueError('Calibration needs one vote record per train question')
    score = evaluator(data_root).score_single_prediction
    shops = sorted({questions[r['id']]['business_id'] for r in rows})
    if len(shops) < 2: raise ValueError('Group calibration needs at least two shops')
    candidates = {}
    for model in ('type', 'type_provenance', 'type_provenance_entity', 'type_quality', 'type_dependency', 'convention_dependency'):
        oof, folds = [], {}
        for shop in shops:
            train = [r for r in rows if questions[r['id']]['business_id'] != shop]
            test = [r for r in rows if questions[r['id']]['business_id'] == shop]
            cal = fit(train, answers, score, model)
            folds[shop] = cal
            oof.extend(dict(id=r['id'], business_id=shop, **decide(r, cal)) for r in test)
        candidates[model] = dict(pa=sum(score(p, answers[p['id']]) for p in oof)/len(rows),
                                 folds=folds, predictions=oof)
    # Simpler model wins ties. Model choice uses OOF, so this estimate still
    # carries selection optimism; it is not an untouched final test set.
    chosen = max(candidates, key=lambda m: candidates[m]['pa'])
    result = fit(rows, answers, score, chosen)
    result.update(objective='PA=(correct-wrong)/N', questions=len(rows),
                  provenance=str(folder.resolve()),
                  evaluation='Leave-one-shop-out thresholds; model selected by OOF PA (selection optimism remains)',
                  oof_pa=candidates[chosen]['pa'],
                  candidate_oof_pa={m: v['pa'] for m, v in candidates.items()},
                  folds=candidates[chosen]['folds'])
    out = Path(out or folder/'calib.json'); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2)+'\n')
    write(folder/'pred_train_oof.jsonl', candidates[chosen]['predictions'])
    apply(folder, result)
    print(json.dumps({k:v for k,v in result.items() if k not in ('folds','thresholds')}, indent=2))
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir',type=Path,help='Train run to fit; omit to apply an existing calibration')
    p.add_argument('--data-root',type=Path,default=DATA_ROOT)
    p.add_argument('--out',type=Path)
    p.add_argument('--calibration',type=Path)
    p.add_argument('--apply-run',type=Path,action='append',default=[])
    args = p.parse_args()
    if args.run_dir:
        result = calibrate(args.run_dir,args.data_root,args.out)
    elif args.calibration:
        result = json.loads(args.calibration.read_text())
        if result.get('split') != 'train': p.error('Calibration must originate from train')
    else: p.error('--run-dir or --calibration is required')
    for folder in args.apply_run: apply(folder,result)


if __name__=='__main__': main()
