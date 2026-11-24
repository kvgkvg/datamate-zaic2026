"""README evidence inventory and train-only convention error triage.

This analysis script is never imported by runtime code. Regexes index evidence;
no extracted convention is applied as a production profile override.
"""
from collections import Counter,defaultdict
import json
import re
from pathlib import Path
from scripts.common import ROOT,DATA_ROOT
from scripts.inventory import load_inventory
from pipeline.common import read,train_data,evaluator

OUT=ROOT/'artifacts/task16'
PROXIES=tuple(f'biz_{n}' for n in (102,104,106,108,109,112,115,116,118,119,120,123,128,130))
PATTERNS={
 'grain':r'lặp lại|cả đơn|cả phiếu|tổng tiền đơn|tổng cả phiếu|mỗi dòng một (?:đơn|lượt)|mỗi lần.*một dòng',
 'row_kinds':r'không phải hàng|dòng không phải|voucher|phí phục vụ|phí ship|dòng trả hàng|số lượng âm|số lượng trả|đơn khách trả lại|không phải đơn bán',
 'alias_tables':r'ghi tắt|tên gọi|họ tên.*thợ',
 'multi_value_columns':r'nhiều việc|mọi việc|nhiều chất|nhiều cách|cách nhau|ghi chung ô|nối bằng',
 'composite_columns':r'dòng xe.*(?:biển|chung)|biển số.*chung|ghi chung một ô',
 'adjustment_links':r'thu máy cũ|sổ nợ|sổ góp|dòng đầu mỗi đơn',
 'name_joins':r'nối.*(?:qua tên|qua mã|với nhau)|không có mã (?:hàng|sản phẩm|khách)',
 'units':r'quy đổi|đơn vị|1 .+ = ',
 'dates':r'dữ liệu có đến|ngày dạng|chia mỗi tháng|ngày cuối|tồn cuối',
 'ledger_semantics':r'công nợ|còn nợ|lô, hạn|giá bán.*áp dụng|kê đơn|hoa hồng|bảo hành|trả góp|bàn.*đơn',
}
BASE={
 'grain':('partial','Order headers and receipt totals already deduplicate; arbitrary extra-column grains are not represented.'),
 'row_kinds':('partial','Legacy return/status and non-goods heuristics exist; README rules, inheritance from later goods and furniture kinds are not represented.'),
 'alias_tables':('ignored','Catalogue aliases exist, but no declared cross-table nickname/abbreviation join.'),
 'multi_value_columns':('partial','Catalogue aliases split; job/service cells lack declared count explosion. Ingredient full-string matching remains intentional.'),
 'composite_columns':('ignored','No declared component extraction.'),
 'adjustment_links':('ignored','No declared cross-ledger already-net contract; standard payment ledgers already exist.'),
 'name_joins':('implemented','Canonical name enrichment/resolver, with ambiguity retained.'),
 'units':('implemented','Mapped conversions, README equations, base quantities; dependent on cached mapping quality.'),
 'dates':('implemented','Profile boundaries, source dates, stock dates, invoice headers; dependent on mapping quality.'),
 'ledger_semantics':('partial','Standard debt/payment/lot/price measures exist; arbitrary schedules and commissions remain unmodeled.'),
 'column_mapping':('mapped-or-extra','Canonical fields execute; extra columns are preserved without implied domain semantics.'),
}


def status(profile, sentence, convention):
    """Distinguish supported canonical header grains from unknown extra grains."""
    mapped=[]
    references={value.casefold() for pair in re.findall(r'\*\*([^*]+)\*\*|`([^`]+)`',sentence) for value in pair if value}
    for table in profile.get('tables',[]):
        for columns in profile.get('mappings',{}).get(table['name'],{}).get('columns',{}).values():
            for raw,hint in columns.items():
                if raw.casefold() in references:
                    value=dict(table=table['name'],role=table['role'],column=raw,field=hint['field'])
                    if value not in mapped:mapped.append(value)
    baseline,implementation=BASE[convention]
    if convention=='grain' and mapped:
        supported={'order_id','order_date','order_ts','customer_id','customer_name','customer_phone',
            'customer_group','payment_method','status','channel','staff_id','staff_name','goods_total',
            'payable_total','order_discount','shipping_fee','paid_at_order','debt_recorded','receipt_total',
            'receipt_id','amount','pay_date','date','unit_price','qty'}
        if all(m['field'] in supported and m['field']!='extra' for m in mapped):
            baseline='implemented'
            implementation='Named fields use existing canonical order/receipt deduplication or event/line arithmetic; no new grain inferred.'
    if convention=='multi_value_columns' and 'nhiều chất' in sentence:
        baseline='implemented'
        implementation='Ingredient strings intentionally retain the complete recorded chain; this README sentence does not specify per-ingredient service counts.'
    if convention=='row_kinds' and ('số lượng âm' in sentence or 'số lượng khách trả lại' in sentence):
        methods={method for rules in profile.get('rules',{}).values() for method in rules.get('return_methods',[])}
        if methods & {'negative_qty','returned_qty_col'}:
            baseline='implemented';implementation='Cached return rules and load-time return evidence mark the invoice returned.'
    return baseline,implementation,mapped


def extract():
    all_rows={};evidence=[]
    for path in sorted((ROOT/'artifacts/inventory').glob('*.json')):
        if path.stem=='verification':continue
        inv=load_inventory(path);shop=inv['shop']
        profile=json.loads((ROOT/f'artifacts/profiles/{shop}.json').read_text())
        all_rows[shop]=dict(split=inv['split'],readme=inv['readme'],rows=sum(s['n_rows'] for s in inv['sources']))
        for number,line in enumerate(inv['readme'].splitlines(),1):
            line=line.strip()
            if not line or line.startswith('#') or re.fullmatch(r'- `[^`]+` \((?:csv|xlsx)\)',line):continue
            classes=[k for k,p in PATTERNS.items() if re.search(p,line,re.I)] or ['column_mapping']
            conventions=[]
            for k in classes:
                baseline,implementation,mapped=status(profile,line,k)
                conventions.append(dict(convention=k,baseline_status=baseline,implementation=implementation,mapped_fields=mapped,
                    task16_status=('schema_and_executor_ready_cloud_profile_pending' if k in ('grain','row_kinds','alias_tables','multi_value_columns','composite_columns','adjustment_links') else 'existing_semantics')))
            evidence.append(dict(shop=shop,split=inv['split'],line=number,sentence=line,conventions=conventions))
    (OUT/'readmes.json').write_text(json.dumps(all_rows,ensure_ascii=False,indent=2)+'\n')
    (OUT/'convention_audit.json').write_text(json.dumps(evidence,ensure_ascii=False,indent=2)+'\n')
    lines=['# TASK 16 README convention inventory','',
        'Complete conservative extraction: every non-heading prose/column/rule line is retained, excluding bare file listings. Long lines can contain several sentences. Class labels are static evidence triage, never runtime rules. Status describes baseline capability, not proof of a correct answer. All 30 train READMEs precede the 14 public READMEs in the JSON; public is inputs only.','',
        '| Shop | README line | Convention | Baseline | Evidence |','|---|---:|---|---|---|']
    for row in sorted(evidence,key=lambda r:(r['split']!='train',r['shop'],r['line'])):
        for c in row['conventions']:
            lines.append(f"| {row['shop']} | {row['line']} | {c['convention']} | {c['baseline_status']} | {row['sentence'].replace('|','/')} |")
    lines+=['','Implementation and limitations:','']+[f'- {k}: {v[0]}. {v[1]}' for k,v in BASE.items()]
    (ROOT/'docs/TASK_16_convention_audit.md').write_text('\n'.join(lines)+'\n')
    return evidence


def touches(convention,question,specs):
    measures={s.get('measure') for s in specs if s}
    text=question.casefold()
    if convention=='grain': return bool(measures & {'revenue','avg_order_value','purchase_total','new_debt','debt_outstanding_at','debt_collected','other_tables','gross_profit','net_profit'})
    if convention=='row_kinds': return bool(measures & {'revenue','qty_sold_base','most_popular_item','cogs','gross_profit','net_profit','order_count','returned_order_count'})
    if convention=='multi_value_columns': return 'ingredient' in str(specs) or bool(re.search(r'việc|dịch vụ|lượt sửa|hoạt chất',text))
    if convention=='alias_tables': return bool(re.search(r'thợ|nhân viên|tên hàng|máy|phụ kiện',text))
    if convention=='composite_columns': return bool(re.search(r'biển|dòng xe|xe ',text))
    if convention=='adjustment_links': return bool(re.search(r'nợ|góp|thu máy|đổi máy|khách trả',text))
    if convention=='ledger_semantics': return bool(measures & {'debt_outstanding_at','debt_age','debt_collected','new_debt','expiring_lots','expiring_lots_value','nearest_expiry_lot','rx_share','ingredient_revenue','price_on','price_increase_effect'})
    return False


def triage(evidence):
    baseline=ROOT/'artifacts/runs/train_r4x10'
    questions,answers=train_data(baseline,DATA_ROOT); score=evaluator().score_single_prediction
    executions=defaultdict(list)
    for row in read(baseline/'exec.jsonl'): executions[row['question_id']].append(row)
    statements=defaultdict(lambda:defaultdict(list))
    for row in evidence:
        if row['split']!='train': continue
        for c in row['conventions']:
            if c['baseline_status'] in ('ignored','partial'):
                statements[row['shop']][c['convention']].append(dict(line=row['line'],sentence=row['sentence']))
    rows=[]
    for pred in read(baseline/'pred_train_oof.jsonl'):
        q=questions[pred['id']];shop=q['business_id']
        if shop not in PROXIES or score(pred,answers[pred['id']])==1: continue
        samples=executions[pred['id']]; specs=[s.get('spec',{}) for s in samples]
        matched=[k for k in statements[shop] if touches(k,q['question'],specs)]
        rows.append(dict(id=pred['id'],shop=shop,question=q['question'],baseline=pred,
            train_reference=answers[pred['id']],
            baseline_status='abstain' if pred['type']=='abstain' else 'wrong',
            convention_classes=matched,readme_evidence={k:statements[shop][k] for k in matched},
            classification='touches_partially_or_unmodeled_convention' if matched else 'no_task16_convention_evidence',
            causal_status='hypothesis_only_not_confirmed_by_profile_intervention',
            generated_measures=dict(Counter(s.get('measure','invalid') for s in specs)),
            executor_errors=dict(Counter(s.get('error') for s in samples if s.get('error')))))
    (OUT/'proxy_audit.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
    summary={shop:dict(Counter(k for r in rows if r['shop']==shop for k in r['convention_classes'])) for shop in PROXIES}
    (OUT/'proxy_convention_counts_before.json').write_text(json.dumps(summary,indent=2)+'\n')


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    triage(extract())


if __name__=='__main__':main()
