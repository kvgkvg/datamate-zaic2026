"""Apply the final two proven refinements without rebuilding unaffected shops.

Compatibility proof: profile repair output is unchanged and every mapped raw
cell parsed successfully. The only builder change also checks raw labels for
aggregate furniture; it can change retained rows only where a mapped label
failed to parse. Earlier canonical snapshots and their source hash are retained
in the record rather than relabeled as having been rebuilt with new code.
"""
import hashlib
import json
import subprocess
import sys
from pathlib import Path
from canon.profile import Profile
from canon.repair import repair_profile
from scripts.common import ROOT,DATA_ROOT
from scripts.task15_rebuild import source_hash,OUT


def main():
    before=json.loads((OUT/'profile_before_refinement.json').read_text())
    inventory=json.loads((OUT/'before.json').read_text())
    identity=source_hash();changes=[]
    for shop,raw in sorted(inventory.items()):
        if raw['raw_rows']>300000:continue
        inv=json.loads((ROOT/f'artifacts/inventory/{shop}.json').read_text())
        folder=DATA_ROOT/inv['split']/'data'/shop
        readme='\n'.join(p.read_text(encoding='utf-8-sig') for p in folder.iterdir() if p.name.casefold()=='readme.md')
        profile=Profile.model_validate_json((ROOT/f'artifacts/profiles/{shop}.json').read_text())
        fixed,_=repair_profile(profile,readme)
        digest=hashlib.sha256(fixed.model_dump_json(exclude={'extra_columns'}).encode()).hexdigest()
        path=OUT/f'rebuild_{shop}.json';record=json.loads(path.read_text())
        if record.get('source_hash')==identity:continue
        has_failures=any(m.get('total',0)>m.get('parsed',0) for m in record['diagnostics'].get('parse',[]))
        changed=before[shop]['profile_sha256']!=digest or has_failures
        if changed:
            print('REFINE',shop,'profile_changed',before[shop]['profile_sha256']!=digest,'raw_parse_failures',has_failures,flush=True)
            subprocess.run([sys.executable,'-m','scripts.task15_rebuild',shop],check=True)
            changes.append(shop)
        else:
            record['compatible_source_hashes']=sorted(set(record.get('compatible_source_hashes',[]))|{identity})
            record['compatibility_proof']=dict(profile_sha256=digest,raw_parse_failed=0,
                changes='unit-column disambiguation and raw aggregate-label recognition only')
            path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')
    records=[json.loads(p.read_text()) for p in sorted(OUT.glob('rebuild_*.json'))]
    (OUT/'rebuild.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
    (OUT/'refined_shops.json').write_text(json.dumps(changes,indent=2)+'\n')


if __name__=='__main__':main()
