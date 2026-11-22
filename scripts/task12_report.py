"""Render TASK 12 train and label-free public evidence, never public scores."""
from collections import Counter
import json
from pathlib import Path
from scripts.common import ROOT
from scripts.task11_report import public_stats, format_reasons

OUT=ROOT/'artifacts/task12'


def read(name):return json.loads((OUT/name).read_text())


def count_check(row,field):
    c=row['consistency'].get(field,{})
    n=c.get('compared',0);m=c.get('mismatch',0)
    return f'{m:,}/{n:,} ({100*m/n:.2f}%)' if n else 'N/A'


def entity_failures(name):
    counts=Counter()
    for line in (ROOT/'artifacts/runs'/name/'exec.jsonl').open():
        row=json.loads(line)
        reason=row.get('result',{}).get('reason',row.get('error',''))
        if not any(term in reason for term in ('Không tìm thấy thực thể','Tên thực thể')):continue
        mentions=(row.get('spec') or {}).get('entities',[])
        for mention in mentions:
            counts[(mention['dim'],mention['text'],reason.splitlines()[0])]+=1
    rows=[dict(dim=k[0],text=k[1],reason=k[2],samples=n) for k,n in counts.most_common()]
    (OUT/(name+'_entity_failures.json')).write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')


def main():
    before=read('before.json');after=read('after.json');rebuild=read('rebuild.json')
    bmap={r['shop']:r for r in before};amap={r['shop']:r for r in after}
    warning_shops=sorted(r['shop'] for r in rebuild if r.get('warnings'))
    hint_shops={r['shop'] for r in before if r['coverage']['gpu_reprofile']}
    staff_review=[]
    for row in before:
        if 'staff_id' not in row['coverage']['missing']['orders']:continue
        profile=json.loads((ROOT/f"artifacts/profiles/{row['shop']}.json").read_text())
        if (any(t['role']=='other:staff' for t in profile['tables']) and
                any(h['field']=='staff_name' for t in profile['tables'] if t['role'] in ('orders','sales','lines')
                    for columns in profile['mappings'][t['name']]['columns'].values() for h in columns.values())):
            staff_review.append(row['shop'])
    for name in ('train_r2_lso','train_r2_t12','public_r1_t11','public_r1_t12'):entity_failures(name)
    stats={name:public_stats(ROOT/'artifacts/runs'/name) for name in ['public_r1_t11','public_r1_t12']}
    for value in stats.values():
        value['overall']={}
        for level in ('questions','samples'):
            combined=Counter()
            for counts in value[level].values(): combined.update(counts)
            value['overall'][level]=dict(combined)
    (OUT/'public_stats.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2)+'\n')
    lines=['# TASK 12 results','',
      'Public diagnostics use inputs, stored specifications and execution traces only. No public reference file was read and no public evaluation was run. No LLM generation or model downloads. Canon builds and replay execute one shop at a time; shops above 300,000 inventoried raw rows are skipped.', '',
      '## Train calibration', '', *(OUT/'train_eval.log').read_text().splitlines()[:2], '',
      '`train_r2_t12` copies `train_r2_lso` specifications and re-executes with `--leave-shop-out --n 5 --workers 1`. `pipeline.calibrate` fits output-specific thresholds on train and applies them to both train and public. This PA is an in-sample calibration fit, not a held-out accuracy estimate.', '',
      '## Generic changes and provenance','',
      '- Persist missing line amounts using qty × unit price minus mapped line discount; then the merchandise total of a single-line order; then its payable total. Multi-line amounts remain missing when arithmetic is unavailable. Recorded amounts keep precedence. Payable fallback includes any recorded order-level charges; it is never spread across items.',
      '- Retain existing unit conversion precedence: recorded qty_base, explicit base-quantity profile, matching base unit, resolved conversion, then the rulebook base-unit default for undefined units. Unresolved/cyclic defined conversions remain missing. Per-shop counts and rules are in manifest diagnostics and `artifacts/task12/rebuild.json`.',
      '- Preserve an explicit clock from a mapped order-date column as order_ts. Date-only cells never imply a recorded midnight. Per-shop clock availability, missing counts and precedence are retained in `after.json`. Unmapped clocks and other potentially missing fields are listed for re-profiling, not guessed.',
      '- Exclude subtotal labels in any mapped or preserved raw column when product identity/quantity/unit price are absent. Retain embedded monetary totals as audit evidence. Repeated header filtering remains before fill-down.',
      '- Exclude a single-cell annotation with an explicit note prefix in any raw column, before fill-down. Customer/unit/extra-column annotations otherwise become empty sale lines. Multi-cell records, including genuine sales with note text, remain intact.',
      '- For separate header/detail profiles sharing the identical source and raw amount column, sum the detail amount into headers only when at least 95% of available detail rows independently agree with qty × price minus line discount. This repairs first-line-as-order-total aggregation without changing genuine order-total columns.',
      '- Canonical dates normalize at Shop load. Row/vector date filters use typed ISO values; numeric canonical filters coerce numeric strings. Malformed ID/number comparisons and name-valued thresholds produce typed invalid-spec abstentions.',
      '- Repair invalid redundant period bounds; clamp an explicit date-range end overflowing a month (day ≤31) to its actual month end, including nested/comparison periods. Explicit invalid query dates and shifts with no shift remain invalid. All repairs are traced.',
      '- Existing accent-insensitive token-set matching, packaging initialisms, exact code/category precedence and conservative tie margins remain. Add explicit category/group-prefix routing only to an exactly matching recorded category, retaining a category filter. Ambiguous product variants still abstain.', '',
      '## Consistency checks before and after','',
      'Cells show mismatches / compared orders (rate), using all recorded statuses and a tolerance of max(1 dong, 1e-5 × total). Incomplete line sums are excluded and counted in the JSON audit. Payable comparisons add mapped order discount and subtract mapped shipping; unmapped fees/taxes/discounts can still cause genuine non-equivalence. Checks do not infer missing monetary semantics or change signs to force agreement. Derived single-line fallback comparisons are not independent evidence. Newly derived amounts make some previously inapplicable checks applicable, so overall mismatch counts are not a paired cohort; inspect each shop’s numerator and denominator.', '',
      '| Shop | Goods before → after | Adjusted payable before → after | Orphan lines before → after |','|---|---|---|---:|']
    for b in before:
        a=amap[b['shop']]
        lines.append(f"| {b['shop']} | {count_check(b,'goods_total')} → {count_check(a,'goods_total')} | {count_check(b,'payable_total')} → {count_check(a,'payable_total')} | {b['consistency'].get('orphan_lines',0)} → {a['consistency'].get('orphan_lines',0)} |")
    annotation_file=OUT/'annotation_rebuild.json'
    if annotation_file.exists():
        lines += ['', 'Final annotation rebuilds are selected by measured missing amounts, with the same raw-row ceiling. Every stored sample for a rebuilt shop is invalidated and replayed; unaffected execution records retain unchanged engine/canonical inputs. Earlier executions are preserved as `exec_before_annotations.jsonl`.', '',
                  '| Shop | Missing line amounts before → after | Final annotation exclusions |','|---|---:|---:|']
        for row in json.loads(annotation_file.read_text()):
            if row['status']=='rebuilt':
                count=sum(r.get('annotation_rows',0) for r in row['exclusions'])
                lines.append(f"| {row['shop']} | {row['missing_before']} → {row['missing_after']} | {count} |")
    lines += ['', 'The first-pass footer audit below treats totals as positional daily candidates using the preceding sale day/source. It exposed a scope defect in the audit itself: monthly footers were compared with a single day. These counts are retained as diagnostic evidence, not asserted equivalent totals. The subsequent raw-label pass below distinguishes daily, monthly and whole-source totals; references without explicit recoverable scope remain unverified. Canon aggregates include all statuses; no best-fitting sign/status policy is chosen.', '',
      '| Shop | References | Embedded before | Embedded after |','|---|---:|---:|---:|']
    for r in rebuild:
        if r['status']!='rebuilt':continue
        b=r['embedded_before'];a=r['embedded_after']
        lines.append(f"| {r['shop']} | {b['references']} | {b['mismatch']}/{b['compared']} | {a['mismatch']}/{a['compared']} |")
    lines += ['', 'Definitive scoped checks use explicit raw footer labels to determine day/month/source scope, selecting each source’s recorded order identities. Overlapping exports can share deduplicated orders; the first header source is not treated as exclusive membership. For this table, before is reconstructed with the builder from HEAD `354e978` on identical raw inputs/profiles; after uses persisted TASK 12 canon. This code baseline differs from the original persisted snapshots in the preceding tables, some of which had not been rebuilt with TASK 11. Source hash/provenance is in `scoped_baseline.json`. Sums use available canonical amounts; missing amount coverage is separately reported and an agreement does not prove completeness. An order spanning a physical file boundary remains a potential partial-source limitation.', '',
              '| Shop | Scoped before → after | Day after | Month after | Unverified after |','|---|---:|---:|---:|---:|']
    for row in read('scoped_totals.json'):
        c=row['checks'];b=row['before'];total=len(row['references'])
        lines.append(f"| {row['shop']} | {b.get('mismatch',0)}/{b.get('compared',0)} → {c.get('mismatch',0)}/{c.get('compared',0)} | {c.get('day_mismatch',0)}/{c.get('day_compared',0)} | {c.get('month_mismatch',0)}/{c.get('month_compared',0)} | {total-c.get('compared',0)} |")
    lines += ['', 'Calendar-footer candidates across all partitions of the same profile-declared logical export are shown separately. A physical file may stop mid-day/month; the next file can carry a footer including the preceding partition. This grouping follows profile table membership, not whichever total matches best, and excludes unrelated logical tables. Source-only totals retain their physical scope. No reconstructed-before calendar figure is asserted for this supplementary pass.', '',
              '| Shop | Logical-export calendar mismatches / compared | Whole-shop calendar candidate when different |','|---|---:|---|']
    from canon.builder import load_tables
    from scripts.task12_scoped_totals import logical_values, compare
    import gc
    logical=[]
    for row in read('scoped_totals.json'):
        tables,_=load_tables(ROOT/'artifacts/canon'/row['shop'])
        profile=json.loads((ROOT/f"artifacts/profiles/{row['shop']}.json").read_text())
        refs=[r for r in row['references'] if r['scope'] in ('day','month')]
        check=compare(refs,logical_values(tables,profile,refs))
        entry=dict(shop=row['shop'],checks=check);candidate='—'
        if check.get('mismatch',0):
            from scripts.task12_scoped_totals import scoped_values
            identities=set(tables['orders'].order_id)
            whole=compare(refs,scoped_values(tables,{r['source']:identities for r in refs}))
            entry['whole_shop_calendar_candidate']=whole
            candidate=f"{whole.get('mismatch',0)}/{whole.get('compared',0)}; semantic scope not inferred"
        logical.append(entry)
        lines.append(f"| {row['shop']} | {check.get('mismatch',0)}/{check.get('compared',0)} | {candidate} |")
        del tables;gc.collect()
    (OUT/'logical_totals.json').write_text(json.dumps(logical,ensure_ascii=False,indent=2,default=str)+'\n')
    physical=read('scoped_totals.json')
    compared=sum(r['checks'].get('source_compared',0) for r in physical)+sum(r['checks'].get('compared',0) for r in logical)
    mismatches=sum(r['checks'].get('source_mismatch',0) for r in physical)+sum(r['checks'].get('mismatch',0) for r in logical)
    lines += ['', f'Using physical scope for source-only totals and profile-declared logical partitions for calendar totals: **{mismatches}/{compared} mismatches** after rebuilding. Remaining differences are retained as export/profile inconsistencies; no line amount, sign, scale or allocation is changed merely to force agreement.', '']
    lines += ['', 'Summary-sheet payment candidates (after rebuild): fields tagged payment/money have no receipt/refund/net subtype, so all recorded method/sign aggregates are compared and no best-fit meaning is assigned. These checks were added after the baseline capture; no before figure is fabricated. Full candidate comparisons are in `after.json`.', '',
              '| Shop | Summary field | Method / sign | Mismatches / days |','|---|---|---|---:|']
    for row in after:
        for c in row.get('summary_candidates',[]):
            lines.append(f"| {row['shop']} | {c['table']}.{c['field']} | {c['method']} / {c['sign']} | {c['mismatch']}/{c['compared']} |")
    lines += ['', 'Per-reference mismatch examples, exclusion counts, repairs and build warnings are retained in `rebuild.json`; all-shop fields, rates, incomplete counts, source coverage and unused source manifests are in `before.json` / `after.json`. Unmapped summary sheets or extra-table columns without a documented sales-measure/date mapping are not independently reconcilable; these are coverage limitations, not successful checks.', '',
              '## Public label-free replay','',
              '“Answered” includes evidence-backed unanswerable outputs. Question abstention reason is the most frequent sample failure (lexical tie break); vote policy/ties are separate. Complete sample-level and question-level distributions, overall and per shop, are in `artifacts/task12/public_stats.json`.', '',
              '| Shop | Answered before → after | Abstain after | Failure reasons after |','|---|---:|---:|---|']
    totals=[]
    for name in stats:
        total=Counter()
        for c in stats[name]['questions'].values():total.update(c)
        totals.append(total)
    for shop,a in stats['public_r1_t12']['questions'].items():
        b=stats['public_r1_t11']['questions'][shop]
        lines.append(f"| {shop} | {b.get('answered',0)} → {a.get('answered',0)} | {sum(v for k,v in a.items() if k!='answered')} | {format_reasons(a).replace('|','/')} |")
    lines += ['',f"Overall questions answered: **{totals[0]['answered']} → {totals[1]['answered']} / 1,000**; after abstentions: **{sum(v for k,v in totals[1].items() if k!='answered')}**. These are coverage statistics, not public accuracy.", '',
              'Overall question abstention reasons: '+format_reasons(totals[1])+'.', '',
              '| Shop | Samples answered | Samples abstain | Sample failure reasons |','|---|---:|---:|---|']
    overall=Counter()
    for shop,a in stats['public_r1_t12']['samples'].items():
        overall.update(a)
        lines.append(f"| {shop} | {a.get('answered',0)} | {sum(v for k,v in a.items() if k!='answered')} | {format_reasons(a).replace('|','/')} |")
    lines += ['', f"Overall samples answered: {overall['answered']}/5,000; abstain: {sum(v for k,v in overall.items() if k!='answered')}. Failure reasons: {format_reasons(overall)}.", '',
              '## Entity failure analysis','',
              'Input-only mention counts from both original train and public traces are saved in `*_entity_failures.json`. Frequent failures include descriptions of customer-frequency groups generated as person names, short product families with multiple catalog variants, and absent catalog identities. Existing token normalization already handles accent/case/spacing and numeric packaging abbreviations. No region-specific synonyms or shop-specific aliases were added, and no ambiguous size/strength variant is selected by lowering confidence.', '',
              '## GPU re-profile and cloud rebuild','',
              'The pre-build audit lists unmapped date/time-, money- and ID-like columns, plus mapped date cells carrying explicit clocks. These are conservative Stage B/C review candidates, not proof that every candidate is the missing semantic field. Full source columns, mapped fields and example values appear in `before.json`.', '',
              'GPU profile-review candidates: '+', '.join('`'+r['shop']+'`' for r in before if r['coverage']['gpu_reprofile'])+'.','',
              'Additional profile review from build warnings: '+', '.join('`'+shop+'`' for shop in warning_shops if shop not in hint_shops)+'. Warnings include non-sales fill-down rules requiring an unavailable order_id, invalid/conflicting unit conversions, and missing separate-return tables. These source/profile limitations remain explicit; no unsupported relationship or conversion is guessed.', '',
              'Additional staff-identity linkage review: '+', '.join('`'+shop+'`' for shop in staff_review)+'. These profiles record transaction staff_name and a separate staff catalogue, while canonical staff_id is missing. No identity join or full-name alias is invented from that incomplete mapping.', '',
              '| Shop | Build warnings by kind |','|---|---|']
    for row in rebuild:
        if row.get('warnings'):
            kinds=Counter(w['kind'] for w in row['warnings'])
            lines.append(f"| {row['shop']} | "+'; '.join(f'{k}: {v}' for k,v in sorted(kinds.items()))+' |')
    lines += ['',
              'Cloud rebuild required (not built locally): '+', '.join(f"`{r['shop']}` ({r['raw_rows']:,} raw rows)" for r in rebuild if r['status']=='cloud_required')+'.','',
              '## Verification and artifacts','',
              'Full suite: **189 tests passed** using `.venv/bin/python -m unittest discover -s tests`; log in `artifacts/task12/tests.log`. Regression tests cover precedence, multi-line abstention, raw subtotal/annotation preservation and exclusion, timestamp derivation, shared detail/header aggregation, signed returns, strict malformed plans, nested period repairs, typed filters, category ambiguity, incomplete-sum exclusion, footer scope, overlapping export membership, logical export partitions and summary candidate comparisons. `git diff --check` passed.', '',
              'Replay copies: `artifacts/runs/public_r1_t12`, `artifacts/runs/train_r2_t12`. Reproduction: audit before → sequential rebuild → audit after → exec/vote copied specs → train calibration → apply train thresholds to public → report. Audit scripts never load labels. Train evaluation/calibration are the only label-aware steps.', '',
              'The repository `.git` is read-only. Commit and verified bundle are produced with a writable temporary Git directory; see `artifacts/task12/commit.txt` and `artifacts/task12/task12-label-free-gap.bundle`. An unrelated working-tree change in `scripts/cloud_bootstrap.py` is excluded from this commit. No push.']
    (ROOT/'docs/TASK_12_results.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__':main()
