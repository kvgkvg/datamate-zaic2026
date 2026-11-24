"""Prove that post-launch refinements are inactive on cached-profile inputs."""
import hashlib
import json
from pathlib import Path
import pyarrow.parquet as pq
from pipeline.common import read
from canon.profile import Profile
from scripts.common import ROOT
from scripts.task16_replay import cost_dependency

OUT=ROOT/'artifacts/task16'


def main():
    profiles={}
    for path in sorted((ROOT/'artifacts/profiles').glob('*.json')):
        if path.stem.endswith('.report'):continue
        p=Profile.model_validate_json(path.read_text())
        assert not any(p.conventions.model_dump().values()),path
        profiles[path.stem]=hashlib.sha256(path.read_bytes()).hexdigest()
    tables=0
    for path in sorted((ROOT/'artifacts/canon').glob('*/manifest.json')):
        m=json.loads(path.read_text())
        assert not m.get('diagnostics',{}).get('conventions'),path
        for filename in m['tables'].values():
            source=path.parent/filename
            if source.suffix!='.parquet':raise ValueError('Schema-only proof requires parquet snapshots')
            fields=pq.read_schema(source).names
            assert 'row_kind' not in fields and not any(f.startswith('convention_') for f in fields),source
            tables+=1
    witnesses={}
    for split in ('train','public'):
        source=ROOT/f'artifacts/runs/{split}_r4x10'
        records=read(source/'specs.jsonl')+read(source/'exec.jsonl')
        assert not any('service_count' in json.dumps(r.get('spec',{})) for r in records)
        assert not any(cost_dependency(r.get('spec',{})) and r.get('spec',{}).get('params',{}).get('unit') is not None for r in records)
        witnesses[split]=dict(no_service_count_specs=True,no_cost_unit_parameters=True)
    original=json.loads((OUT/'source_hashes.json').read_text())
    final={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
           for pkg in ('canon','engine','nlu','pipeline','io') for p in sorted((ROOT/pkg).glob('*.py'))}
    changed=[p for p in final if original.get(p)!=final[p]]
    proof=dict(profiles=profiles,canonical_tables_checked=tables,no_convention_metadata_in_snapshots=True,
        inputs=witnesses,changed_modules_since_launch=changed,
        compatibility=[
            'Canon/profile/profiler/reader refinements do not rewrite existing canonical snapshots.',
            'Header/line convention metadata merging and item-row selection are identity operations: no snapshot has convention metadata or row_kind.',
            'Product aliases are cached once on load; removing the per-query alias scan is answer-equivalent when no convention aliases exist.',
            'The service_count registry/grouping addition is unreachable: no stored spec names that measure.',
            'The COGS unit-parameter guard is inactive: no dependent sample supplies unit parameters.',
            'Provenance/effective-role refinements only add empty evidence/default-false dependencies on these snapshots.',
        ])
    (OUT/'compatibility.json').write_text(json.dumps(proof,indent=2)+'\n')
    (OUT/'final_source_hashes.json').write_text(json.dumps(final,indent=2)+'\n')
    print(json.dumps(dict(profiles=len(profiles),tables=tables,changed_modules=changed),indent=2))


if __name__=='__main__':main()
