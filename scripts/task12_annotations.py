"""Rebuild shops exposing empty measures after the expanded annotation filter.

Candidates come from measured missing-line-amount counts, never shop names or
labels. Preserve executions for unchanged shops; invalidate every sample of a
changed shop before the normal resumable executor replays it.
"""
import gc
import json
import shutil
from collections import Counter
from pathlib import Path
from canon.builder import build_shop
from canon.profile import Profile
from scripts.common import ROOT, DATA_ROOT

OUT=ROOT/'artifacts/task12'


def main():
    report=[]
    for path in sorted((ROOT/'artifacts/canon').glob('*/manifest.json')):
        manifest=json.loads(path.read_text())
        if not manifest['diagnostics'].get('derivations',{}).get('line_amount_missing',0):continue
        shop=path.parent.name
        inv=json.loads((ROOT/f'artifacts/inventory/{shop}.json').read_text())
        count=sum(s['n_rows'] for s in inv['sources'])
        if count>300000:
            report.append(dict(shop=shop,status='cloud_required',raw_rows=count));continue
        print('ANNOTATIONS',shop,count,flush=True)
        profile=Profile.model_validate_json((ROOT/f'artifacts/profiles/{shop}.json').read_text())
        tables,diagnostics=build_shop(profile,DATA_ROOT/inv['split']/'data'/shop,path.parent)
        report.append(dict(shop=shop,status='rebuilt',raw_rows=count,
            missing_before=manifest['diagnostics']['derivations']['line_amount_missing'],
            missing_after=diagnostics['derivations']['line_amount_missing'],
            derivations=diagnostics['derivations'],warnings=diagnostics['warnings'],
            exclusions=[r for r in diagnostics['parse'] if 'excluded_export_rows' in r]))
        del tables,diagnostics,profile;gc.collect()
    (OUT/'annotation_rebuild.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+'\n')
    changed={r['shop'] for r in report if r['status']=='rebuilt'}
    for split,name in [('train','train_r2_t12'),('public_test','public_r1_t12')]:
        questions={r['id']:r for r in map(json.loads,(DATA_ROOT/split/'questions.jsonl').open())}
        folder=ROOT/'artifacts/runs'/name
        path=folder/'exec.jsonl';backup=folder/'exec_before_annotations.jsonl'
        if backup.exists():raise ValueError('Annotation refresh already prepared')
        shutil.copy2(path,backup)
        rows=[line for line in path.open() if questions[json.loads(line)['question_id']]['business_id'] not in changed]
        path.write_text(''.join(rows))


if __name__=='__main__':main()
