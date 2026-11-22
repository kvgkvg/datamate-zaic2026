"""Scope daily/month/source footer references from explicit labels, sequentially.

The first rebuild audit retained positional daily candidates. This pass corrects
scope using raw labels and reconstructs a code baseline from the requested HEAD
against the identical raw inputs/profiles, keeping it distinct from persisted
snapshot comparisons.
"""
import gc
import json
import hashlib
import importlib.util
import subprocess
from collections import Counter
import pandas as pd
import numpy as np
from scripts.common import ROOT, DATA_ROOT
from scripts.inventory import read_shop
from scripts.task12_rebuild import OUT, daily
from canon.builder import _mapped, load_tables
from canon.profile import Profile
from canon.money import unit_scale


def scoped_values(tables, membership):
    """A deduplicated order can belong to several overlapping raw exports.

    Header source is first-occurrence lineage, not the membership of a later
    export. Select that export's recorded order identities before aggregating.
    Do not include other sources merely because their calendar windows overlap.
    """
    values={}
    for source, identities in membership.items():
        orders=tables['orders'].loc[tables['orders'].order_id.isin(identities)].copy()
        orders['source']=source
        lines=tables.get('lines',pd.DataFrame())
        subset=dict(orders=orders)
        if 'order_id' in lines: subset['lines']=lines.loc[lines.order_id.isin(identities)]
        values.update(daily(subset))
    return values


def logical_values(tables, profile, refs):
    """Calendar candidates across profile-declared partitions of one export.

    A physical file can stop mid-day/month while its next partition carries a
    footer for the complete calendar period. Unrelated logical tables stay out.
    """
    membership={}
    for source in {r['source'] for r in refs if r['scope'] in ('day','month')}:
        sources={s['name'] for t in profile['tables'] if t['role'] in ('sales','lines','orders')
                 and any(s['name']==source for s in t['sources']) for s in t['sources']}
        orders=tables['orders']
        membership[source]=set(orders.loc[orders.source.isin(sources),'order_id'])
    return scoped_values(tables,membership)


def compare(refs, values):
    counts=Counter();examples=[]
    for ref in refs:
        scope=ref['scope'];counts[scope+'_references']+=1
        date=str(ref['date'])[:10]
        candidates=[v for (source,day,field),v in values.items() if source==ref['source'] and field==ref['field']
                    and (scope=='source' or scope=='day' and day==date or scope=='month' and day[:7]==date[:7])]
        if not candidates or scope=='unknown':continue
        actual=sum(candidates)
        if not np.isfinite(actual):continue
        counts['compared']+=1;counts[scope+'_compared']+=1
        if not np.isclose(actual,ref['value'],rtol=1e-5,atol=1):
            counts['mismatch']+=1;counts[scope+'_mismatch']+=1
            if len(examples)<10:examples.append(dict(**ref,actual=actual))
    return dict(**counts,mismatch_rate=counts['mismatch']/counts['compared'] if counts['compared'] else None,examples=examples)


def main():
    baseline=OUT/'builder_before.py'
    source=subprocess.run(['git','show','354e978:canon/builder.py'],check=True,capture_output=True).stdout
    baseline.write_bytes(source)
    module_spec=importlib.util.spec_from_file_location('canon._task12_builder_before',baseline)
    module=importlib.util.module_from_spec(module_spec);module_spec.loader.exec_module(module)
    (OUT/'scoped_baseline.json').write_text(json.dumps(dict(commit='354e978',
        source_sha256=hashlib.sha256(source).hexdigest(),interpretation='reconstructed code baseline; not the original persisted snapshot'),indent=2)+'\n')
    rebuild=json.loads((OUT/'rebuild.json').read_text());report=[]
    for row in rebuild:
        if row['status']!='rebuilt' or not row['embedded_after']['references']:continue
        shop=row['shop'];print('SCOPED',shop,flush=True)
        inv=json.loads((ROOT/f'artifacts/inventory/{shop}.json').read_text())
        if sum(s['n_rows'] for s in inv['sources'])>300000:raise ValueError('Local raw-row ceiling')
        path=DATA_ROOT/inv['split']/'data'/shop
        readme='\n'.join(p.read_text(encoding='utf-8-sig') for p in path.iterdir() if p.name.casefold()=='readme.md')
        profile=Profile.model_validate_json((ROOT/f'artifacts/profiles/{shop}.json').read_text())
        frames=read_shop(path);metrics=[];membership={}
        for table in profile.tables:
            if table.role not in ('orders','sales','lines'):continue
            mapped=_mapped(profile,table,frames,metrics,unit_scale(readme))
            for source,identities in mapped.groupby('_source').order_id.unique().items():
                membership.setdefault(source,set()).update(v for v in identities if pd.notna(v))
            del mapped
        refs=[m['embedded_total'] for m in metrics if 'embedded_total' in m]
        before_tables,_=module.build(profile.model_copy(deep=True),frames,readme=readme)
        before=compare(refs,scoped_values(before_tables,membership))
        del before_tables
        del frames;gc.collect()
        tables,_=load_tables(ROOT/'artifacts/canon'/shop)
        report.append(dict(shop=shop,before=before,checks=compare(refs,scoped_values(tables,membership)),references=refs,
                           source_membership_counts={source:len(ids) for source,ids in membership.items()}))
        (OUT/'scoped_totals.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+'\n')
        del tables,metrics,profile;gc.collect()
    (OUT/'scoped_totals.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,default=str)+'\n')


if __name__=='__main__':main()
