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


def calibrate(run_dir, data_root=DATA_ROOT, out=None):
    folder = Path(run_dir)
    questions, answers = train_data(folder,data_root)
    rows = read(folder/'pred.jsonl')
    if len(rows)!=len(questions) or {r['id'] for r in rows} != set(questions):
        raise ValueError('Calibration needs one vote record per train question')
    score = evaluator(data_root).score_single_prediction
    grid = sorted({i/20 for i in range(21)} | {1.01} | {r['features']['vote_share'] for r in rows})
    def metrics(subset, tau):
        preds = [decide(r,dict(default_threshold=tau)) for r in subset]
        return dict(pa=sum(score(p,answers[r['id']]) for p,r in zip(preds,subset))/max(1,len(subset)),
                    coverage=sum(p['type']!='abstain' for p in preds)/max(1,len(subset)))
    thresholds = {}
    for kind in sorted({r['candidate']['type'] for r in rows} - {'abstain'}):
        subset = [r for r in rows if r['candidate']['type']==kind]
        # Higher threshold breaks PA ties conservatively.
        thresholds[kind] = max(grid,key=lambda tau:(metrics(subset,tau)['pa'],tau))
    curve = [dict(tau=tau,**metrics(rows,tau)) for tau in grid]
    result = dict(split='train',objective='PA=(correct-wrong)/N',thresholds=thresholds,
                  default_threshold=1.01,curve=curve,questions=len(rows),
                  provenance=str(folder.resolve()),evaluation='training fit; not held-out performance')
    out = Path(out or folder/'calib.json'); out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2)+'\n')
    print('Train fit: tau | PA | coverage')
    for row in curve: print(f'{row["tau"]:.4f} | {row["pa"]:.6f} | {row["coverage"]:.4f}')
    print('Per-output thresholds:',json.dumps(thresholds,sort_keys=True))
    apply(folder,result)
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
