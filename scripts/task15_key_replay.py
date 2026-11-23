"""Rebuild/replay only shops with competing declared product IDs, sequentially."""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from pipeline.common import read,write
from scripts.common import ROOT,DATA_ROOT
from scripts.task15_rebuild import OUT,source_hash


def digest(rows):
    return hashlib.sha256(json.dumps(sorted((r['id'],r['result']) for r in rows),sort_keys=True,
                                    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def command(*args):
    subprocess.run([sys.executable,*args],check=True)


def main():
    baseline=json.loads((OUT/'before.json').read_text());affected=[];identity=source_hash()
    for shop,row in sorted(baseline.items()):
        profile=json.loads((ROOT/f'artifacts/profiles/{shop}.json').read_text())
        competing=any(t['role']=='products' and any(sum(h['field']=='product_id' for h in cols.values())>1
                     for cols in profile['mappings'][t['name']]['columns'].values()) for t in profile['tables'])
        if row['raw_rows']>300000:continue
        if competing:
            affected.append(shop)
            print('KEY_REBUILD',shop,flush=True)
            command('-m','scripts.task15_rebuild',shop)
        else:
            path=OUT/f'rebuild_{shop}.json';record=json.loads(path.read_text())
            record['compatible_source_hashes']=sorted(set(record.get('compatible_source_hashes',[]))|{identity})
            record.setdefault('compatibility_checks',[]).append(dict(source_hash=identity,
                proof='No competing declared product_id mapping; new product-key helper cannot change this shop'))
            path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    unchanged={}
    for split,data_split in [('train','train'),('public','public_test')]:
        folder=ROOT/f'artifacts/runs/{split}_r4_t15'
        questions={q['id']:q for q in read(DATA_ROOT/data_split/'questions.jsonl')}
        rows=read(folder/'exec.jsonl')
        kept=[r for r in rows if questions[r['question_id']]['business_id'] not in affected]
        removed=[r for r in rows if questions[r['question_id']]['business_id'] in affected]
        unchanged[split]=digest(kept)
        if removed:
            write(OUT/f'{split}_key_replay_before.jsonl',removed)
            write(folder/'exec.jsonl',kept)
            print('KEY_EXEC',split,len(removed),flush=True)
            command('-m','pipeline.run','--split',split,'--stage','exec','--run-dir',str(folder),
                    '--workers','1','--n','5','--max-tokens','2048','--thinking','off',
                    *(['--leave-shop-out'] if split=='train' else []))
        new=read(folder/'exec.jsonl')
        assert digest([r for r in new if questions[r['question_id']]['business_id'] not in affected])==unchanged[split]
        assert len(new)==len(rows) and len({r['id'] for r in new})==len(rows)
    train=ROOT/'artifacts/runs/train_r4_t15';public=ROOT/'artifacts/runs/public_r4_t15'
    command('-m','pipeline.run','--split','train','--stage','vote','--run-dir',str(train),
            '--workers','1','--n','5','--max-tokens','2048','--thinking','off','--leave-shop-out')
    command('-m','pipeline.calibrate','--run-dir',str(train))
    command('-m','pipeline.run','--split','public','--stage','vote','--run-dir',str(public),
            '--workers','1','--n','5','--max-tokens','2048','--thinking','off','--calibration',str(train/'calib.json'))
    (OUT/'pre_key_replay_source_hashes.json').write_bytes((OUT/'source_hashes.json').read_bytes())
    files=[p for pkg in ('canon','engine','nlu','pipeline') for p in sorted((ROOT/pkg).glob('*.py'))]
    (OUT/'source_hashes.json').write_text(json.dumps({str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},indent=2)+'\n')
    (OUT/'key_replay.json').write_text(json.dumps(dict(shops=affected,unchanged_answer_hashes=unchanged),indent=2)+'\n')
    records=[json.loads(p.read_text()) for p in sorted(OUT.glob('rebuild_*.json'))]
    (OUT/'rebuild.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    command('-m','scripts.task15_report')


if __name__=='__main__':main()
