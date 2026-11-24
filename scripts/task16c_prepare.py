"""Prepare evidence-aware Stage F requests from archived bounded contexts."""
import hashlib
import json
from pathlib import Path
import shutil
from canon.profiler import requests_for
from llm.batch import prepare, write_jsonl
from scripts.common import ROOT


def main():
    out=ROOT/'artifacts/task16c/cloud'; directory=out/'profiler/F';directory.mkdir(parents=True,exist_ok=True)
    source=ROOT/'artifacts/profiler/F/requests.jsonl'
    seen=set(); records=[]
    for line in source.read_text().splitlines():
        request=json.loads(line);shop,kind,key,_=json.loads(request['id'])
        if shop in seen:continue
        seen.add(shop);context=json.loads(request['messages'][1]['content'])
        records.extend(requests_for(shop,'F',key,context))
        profiles=out/'profiles';profiles.mkdir(exist_ok=True)
        shutil.copyfile(ROOT/f'artifacts/profiles_t16_llm/{shop}.json',profiles/f'{shop}.json')
    inventory=out/'inventory'
    if not inventory.exists():inventory.symlink_to(ROOT/'artifacts/inventory',target_is_directory=True)
    write_jsonl(directory/'requests.jsonl',records);prepare(directory/'requests.jsonl')
    manifest=dict(shops=len(seen),requests=len(records),choices=sum(r['n'] for r in records),
        source=str(source.relative_to(ROOT)),source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        prepared_sha256=hashlib.sha256((directory/'requests.jsonl').read_bytes()).hexdigest(),
        contexts='Existing bounded Stage F source samples; no raw shops loaded during preparation.',launched=False)
    (out.parent/'cloud_preparation.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(manifest,indent=2))

if __name__=='__main__':main()
