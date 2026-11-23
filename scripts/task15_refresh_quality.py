"""Refresh added conversion dependencies without changing stored answers.

The sole post-replay feature change is monotone: add three conversion-table
fields to the dependency set. Existing dependencies, answers and all other
quality features are unchanged. Vote and train OOF calibration must follow.
"""
import hashlib
import json
from pathlib import Path
import shutil
import pandas as pd
from engine import QuerySpec
from pipeline.common import read,write
from pipeline.quality import conversion_dependencies
from scripts.common import ROOT,DATA_ROOT

OUT=ROOT/'artifacts/task15'


def answer_hash(rows):
    return hashlib.sha256(json.dumps([(r['id'],r['result']) for r in rows],sort_keys=True,
                                    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def main():
    original=json.loads((OUT/'source_hashes.json').read_text())
    for name,digest in original.items():
        if name!='pipeline/quality.py':
            assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    report={}
    for split,data_split in [('train','train'),('public','public_test')]:
        folder=ROOT/f'artifacts/runs/{split}_r4_t15';path=folder/'exec.jsonl'
        questions={q['id']:q for q in read(DATA_ROOT/data_split/'questions.jsonl')}
        rows=read(path);old_hash=answer_hash(rows);count=0
        before_hash=hashlib.sha256(path.read_bytes()).hexdigest()
        for shop in sorted({questions[r['question_id']]['business_id'] for r in rows}):
            manifest=json.loads((ROOT/f'artifacts/canon/{shop}/manifest.json').read_text())
            filename=manifest['tables'].get('unit_conversions')
            unit_path=ROOT/'artifacts/canon'/shop/filename if filename else None
            units=(pd.read_parquet(unit_path) if unit_path.suffix=='.parquet' else pd.read_pickle(unit_path)) if unit_path else pd.DataFrame()
            bad={field:units.empty or field not in units or units[field].isna().any() for field in ('product','unit','factor_to_base')}
            for row in rows:
                if questions[row['question_id']]['business_id']!=shop or not row.get('spec_valid') or not row.get('spec'):continue
                deps=conversion_dependencies(QuerySpec.model_validate(row['spec']))
                if not deps:continue
                quality=row.setdefault('quality',{})
                quality['quality_dependencies']=sorted(set(quality.get('quality_dependencies',[]))|{'.'.join(d) for d in deps})
                quality['dependency_quality_failed']=bool(quality.get('dependency_quality_failed')) or any(bad[field] for _,field in deps)
                count+=1
            del units
        assert old_hash==answer_hash(rows),'Feature refresh changed answers'
        write(path,rows)
        report[split]=dict(samples=len(rows),conversion_dependency_samples=count,answers_sha256=old_hash,
                           exec_before_sha256=before_hash,exec_after_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    shutil.copyfile(OUT/'source_hashes.json',OUT/'execution_source_hashes.json')
    original['pipeline/quality.py']=hashlib.sha256((ROOT/'pipeline/quality.py').read_bytes()).hexdigest()
    (OUT/'source_hashes.json').write_text(json.dumps(original,indent=2)+'\n')
    (OUT/'feature_refresh.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':main()
