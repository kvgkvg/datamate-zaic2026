"""TASK 13 train-only diagnostics, calibration, and label-free public reporting.

Never invokes evaluate_dataset or opens a public reference file.
"""
from collections import Counter, defaultdict
import json
from pathlib import Path
from pipeline.common import read, write, train_data, evaluator
from engine.period import resolve, previous
from engine.core import day, identity
from nlu.normalize import normalize, fold
from scripts.common import ROOT, DATA_ROOT
from scripts.task11_report import public_stats, format_reasons

OUT = ROOT/'artifacts/task13'
RUN = ROOT/'artifacts/runs'


def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n')


def metrics(rows, answers, score):
    counts = Counter(score(r, answers[r['id']]) for r in rows)
    n = len(rows)
    return dict(n=n, correct=counts[1], wrong=counts[-1], abstain=counts[0],
                pa=(counts[1]-counts[-1])/max(n, 1), coverage=(counts[1]+counts[-1])/max(n, 1))


def equivalent_name(predicted, gold, aliases, score):
    return score(dict(type='string',answer=predicted),dict(type='string',answer=gold,alias=aliases)) == 1


def list_diagnosis(row, answer, score):
    """Observable failure axes, not unsupported causal attribution from labels."""
    spec = row.get('spec') or {}
    pred, gold = row['candidate'].get('answer',[]), answer.get('answer',[])
    tags=[]
    if answer['type'] != 'list': return ['output_type_mismatch']
    if any(not isinstance(v,str) for v in gold): return ['numeric_outputs_missing']
    if len(pred) != len(gold): tags.append('k_or_empty_membership')
    allowed = [[j for j,g in enumerate(gold) if equivalent_name(v,g,(answer.get('alias') or [[]]*len(gold))[j],score)] for v in pred]
    def match(i, used):
        if i == len(allowed): return True
        return any(match(i+1,used|{j}) for j in allowed[i] if j not in used)
    same_set = len(pred)==len(gold) and match(0,set())
    if same_set: tags.append('ordering_only')
    else: tags.append('membership_or_metric')
    if spec.get('measure') == 'most_popular_item': tags.append('distinct_orders_instead_of_base_qty')
    if any(identity(v) in ('lẻ','le','kl','kháchlẻ','khachle') for v in pred): tags.append('walkin_identity_filter')
    if any(identity(v) == identity('Phí phục vụ') for v in pred): tags.append('service_goods_filter')
    # An alias-only error would already score correct under official aliases.
    tags.append('tie_cause_unproven')
    return tags


def percent_diagnosis(row, question):
    spec=row.get('spec') or {}; text=fold(normalize(question['question']))
    p=spec.get('period') or {}; cp=spec.get('compare_period') or {}
    if 'gia' in text and any(t in text for t in ('len gia','tang gia','doi gia')):
        family='price_effect'
        cause='event_window_collapsed_to_day' if p.get('kind')=='day' else 'event_or_window_needs_regeneration_or_canonical_review'
    elif 'thang nay' in text:
        family='month_to_date'; cause='baseline_or_target_window'
        try:
            target=resolve(p,question['as_of_date'])
            baseline=resolve(cp,question['as_of_date']) if cp else previous(target)
            expected=resolve({'kind':'this_month'},question['as_of_date'])
            expected_baseline=previous(expected)
            if ((target.start,target.end,baseline.start,baseline.end)==
                    (expected.start,expected.end,expected_baseline.start,expected_baseline.end)):
                cause='canonical_or_filter_residual'
        except (ValueError,TypeError,AttributeError): cause='invalid_window'
    elif 'ca sang' in text or 'ca chieu' in text:
        family='shift'; cause='shift_scope_baseline_or_operation'
    elif 'tet' in text: family='tet'; cause='window_or_canonical_review'
    elif 'nam truoc' in text: family='year_on_year'; cause='window_or_canonical_review'
    elif 'thang' in text and ('truoc' in text or 'trc' in text):
        family='month_on_month'
        cause='canonical_or_filter_residual'
        try:
            target=resolve(p,question['as_of_date']); baseline=resolve(cp,question['as_of_date']) if cp else previous(target)
            expected=previous(target)
            if (baseline.start,baseline.end)!=(expected.start,expected.end):
                cause='baseline_equals_target' if (baseline.start,baseline.end)==(target.start,target.end) else 'baseline_anchored_to_as_of_or_wrong_month'
        except (ValueError,TypeError,AttributeError): cause='invalid_window'
    else: family='share_or_other'; cause='filter_measure_or_canonical_review'
    return family,cause


def analyze_before(questions, answers, score, after):
    records = read(RUN/'train_r2_t12/pred.jsonl')
    executions=defaultdict(list)
    for row in read(RUN/'train_r2_t12/exec.jsonl'): executions[row['question_id']].append(row)
    diagnostics=[]
    for row in records:
        typ=row['candidate']['type']; answer=answers[row['id']]
        if typ not in ('list','percent') or score(row['candidate'],answer)!=-1: continue
        samples=executions[row['id']]
        winner=next((s for s in samples if s.get('result')==row['candidate']),samples[0] if samples else {})
        entry=dict(id=row['id'],shop=row['business_id'],question=questions[row['id']]['question'],
                   candidate=row['candidate'],gold=answer,spec=winner.get('spec'),evidence=winner.get('evidence'),
                   after_candidate=after[row['id']]['candidate'],after_candidate_score=score(after[row['id']]['candidate'],answer))
        if typ=='list': entry['tags']=list_diagnosis(entry,answer,score)
        else: entry['family'],entry['cause']=percent_diagnosis(entry,questions[row['id']])
        diagnostics.append(entry)
    write(OUT/'errors_before.jsonl',diagnostics)
    counts={}
    for kind in ('list','percent'):
        subset=[r for r in diagnostics if r['candidate']['type']==kind]
        counts[kind]=dict(wrong_candidates=len(subset),
            old_policy_wrong=sum(r['prediction']['type']==kind and score(r['prediction'],answers[r['id']])==-1 for r in records),
            old_policy_correct=sum(r['prediction']['type']==kind and score(r['prediction'],answers[r['id']])==1 for r in records),
            gold_types=dict(Counter(r['gold']['type'] for r in subset)),
            recovered_candidates=sum(r['after_candidate_score']==1 for r in subset))
        if kind=='list':
            cohort=[r for r in subset if r['gold']['type']=='list']
            counts[kind]['gold_list_cohort']=len(cohort)
            counts[kind]['axes_nonexclusive']=dict(Counter(t for r in cohort for t in r['tags']))
        else:
            counts[kind]['families']=dict(Counter(r['family'] for r in subset))
            counts[kind]['causes']=dict(Counter(r['cause'] for r in subset))
    dump(OUT/'error_summary.json',counts)
    return counts


def main():
    OUT.mkdir(exist_ok=True)
    import hashlib
    integrity={}
    for target,source in [('train_r2_t13','train_r2_t12'),('public_r1_t13','public_r1_t12')]:
        specs=(RUN/target/'specs.jsonl').read_bytes()
        assert specs == (RUN/source/'specs.jsonl').read_bytes()
        stored=read(RUN/target/'specs.jsonl')
        executed=read(RUN/target/'exec.jsonl')
        assert len(stored)==len(executed)
        assert {r['id'] for r in stored} == {r['id'] for r in executed}
        integrity[target]=dict(samples=len(executed),specs_sha256=hashlib.sha256(specs).hexdigest())
    original=json.loads((OUT/'source_hashes.json').read_text())
    changed=[name for name,sha in original.items() if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=sha]
    guard=json.loads((OUT/'optional_guard.json').read_text()) if (OUT/'optional_guard.json').exists() else None
    assert not changed or changed==['engine/query.py'] and guard
    if changed:
        assert hashlib.sha256((ROOT/'engine/query.py').read_bytes()).hexdigest()==guard['final_query_sha256']
    integrity['source_changes_after_start']=dict(files=changed,compatibility=guard)
    dump(OUT/'replay_integrity.json',integrity)
    folder=RUN/'train_r2_t13'
    questions,answers=train_data(folder,DATA_ROOT)
    score=evaluator(DATA_ROOT).score_single_prediction
    votes=read(folder/'pred.jsonl'); after={r['id']:r for r in votes}
    ins=read(folder/'pred_train.jsonl'); oof=read(folder/'pred_train_oof.jsonl')
    assert set(after)==set(questions)=={r['id'] for r in ins}=={r['id'] for r in oof}
    calibration=json.loads((folder/'calib.json').read_text())
    summary={}
    for mode,rows in [('in_sample',ins),('out_of_fold',oof)]:
        summary[mode]=dict(overall=metrics(rows,answers,score),
            shops={shop:metrics([r for r in rows if questions[r['id']]['business_id']==shop],answers,score)
                   for shop in sorted({q['business_id'] for q in questions.values()})},
            types={kind:metrics([r for r in rows if answers[r['id']]['type']==kind],answers,score)
                   for kind in sorted({a['type'] for a in answers.values()})})
    dump(OUT/'train_metrics.json',summary)
    errors=analyze_before(questions,answers,score,after)
    public=public_stats(RUN/'public_r1_t13')
    public['predicted_types']=dict(Counter(r['type'] for r in read(RUN/'public_r1_t13/pred_public.jsonl')))
    dump(OUT/'public_stats.json',public)
    lines=['# TASK 13 results','',
        'Train labels are used only for calibration and diagnostics. No released public reference file was read and no evaluation of the released public set was run. No model generation/downloads or canonical rebuilds. Replays execute one shop at a time with workers=1.', '',
        '## Implementation','',
        '- Optional `compare_to` supports previous, same_period_last_year, before_tet, morning and price_increase (n/new_price). The engine resolves windows and enforces coverage. Price events use the first recorded rise to a price; both quantity windows exclude cancelled/returned orders.',
        '- Relative previous month/week is anchored to the target period. Month-to-date clips the preceding month at the same day. Existing WTD, YTD, Tết and afternoon defaults remain rulebook windows. Explicit date ranges remain explicit.',
        '- Temporal replay preserves stored ranges for anchored N-day wording; a prefix comparison no longer consumes the later target month. New structured baselines retain ownership of their baseline.',
        '- Ordered `outputs` evaluate independent scalar measure/period/filter children. `series` computes complete calendar month/week/day periods in asc/desc order. Inventory big units retains [whole, base-unit remainder]. Child failures propagate rather than returning partial lists.',
        '- Popularity now ranks base-unit quantity instead of distinct orders. Scalar/group ties use code ascending. `rank.by=code` expresses a filter-only list; expiry lists sort each item by earliest expiry and deduplicate before top-k; lot tables retain lot rows.',
        '- Prompt schema, catalog and replay accept optional constructs while preserving old specifications. Provenance is a conservative dependency flag from canonical derivation rules, not proof every selected row was derived. Entity confidence is the minimum winning-sample resolution score.', '',
        '## Calibration','',
        'Leave-one-shop-out group k-fold: fit thresholds on the other 29 train shops, then apply to the held-out shop. Thresholds never use held-out-shop labels. Compare type, type+provenance, and type+provenance+entity strata; unseen strata abstain. Higher thresholds and simpler models win ties. Choose the model by pooled OOF PA. That model selection leaves some optimism; this is not an untouched final test estimate.', '',
        f"Selected model: **{calibration['model']}**. Candidate OOF PA: `{json.dumps(calibration['candidate_oof_pa'],sort_keys=True)}`.", '',
        '| Mode | N | Correct | Wrong | Abstain | PA | Coverage |','|---|---:|---:|---:|---:|---:|---:|']
    for mode in summary:
        m=summary[mode]['overall']; lines.append(f"| {mode} | {m['n']} | {m['correct']} | {m['wrong']} | {m['abstain']} | {m['pa']:.6f} | {m['coverage']:.2%} |")
    lines += ['', '| Shop | N | In-sample PA | OOF PA |','|---|---:|---:|---:|']
    for shop,m in summary['in_sample']['shops'].items():
        lines.append(f"| {shop} | {m['n']} | {m['pa']:.4f} | {summary['out_of_fold']['shops'][shop]['pa']:.4f} |")
    lines += ['', 'Per-type tables are grouped by train label type, including wrong predicted types and abstentions in the denominator.', '',
              '| Type | N | In correct/wrong/abstain | In PA | OOF correct/wrong/abstain | OOF PA |','|---|---:|---|---:|---|---:|']
    for kind,m in summary['in_sample']['types'].items():
        o=summary['out_of_fold']['types'][kind]
        lines.append(f"| {kind} | {m['n']} | {m['correct']}/{m['wrong']}/{m['abstain']} | {m['pa']:.4f} | {o['correct']}/{o['wrong']}/{o['abstain']} | {o['pa']:.4f} |")
    lines += ['', '## Error classification','',
        'The local TASK 12 artifacts contain 49 wrong candidate lists whose train label is list: 47 string lists and 2 numeric lists. There are also 17 list candidates with another label type. Thus the spec’s “49 wrong string lists” is a slightly different cohort. All 49 are individually audited in `artifacts/task13/errors_before.jsonl`; all candidate errors, including type mismatches, are retained.', '',
        'List axes below overlap. “Ordering only” means identical membership under official string aliases with a different order; it does not prove a tie. No alias-only failure is asserted: official accepted aliases already count as correct. No tie-only cause is established without criterion-level evidence. Empty lists are flagged under k/membership, not automatically claimed to be a wrong requested k.', '',
        '```json',json.dumps(errors['list'],ensure_ascii=False,indent=2),'```','',
        'Percent diagnostics distinguish event-day collapse, MTD windows, wrong relative MoM baselines, shift scope/operation and residual canonical/filter mismatches. The 199 raw percent candidate errors and the old-policy accepted errors below use different denominators. Residuals are not attributed to rounding, returns or signs without independent evidence. Engine sales already excludes entire returned orders and computes (target−baseline)/baseline. A negative sign is retained for decreases. Existing canonical/profile amount and quantity gaps remain; no alternate return or sign policy is selected to fit labels.', '',
        '```json',json.dumps(errors['percent'],ensure_ascii=False,indent=2),'```','',
        'Recovery counts compare uncalibrated winning candidates on the same original error cohort; they are not coverage or OOF PA.', '',
        '## Public label-free statistics','',
        '| Shop | Answered | Abstain | Failure reasons |','|---|---:|---:|---|']
    total=Counter()
    for shop,counts in public['questions'].items():
        total.update(counts); answered=counts.get('answered',0)
        lines.append(f"| {shop} | {answered} | {sum(counts.values())-answered} | {format_reasons(counts).replace('|','/')} |")
    samples=Counter()
    for counts in public['samples'].values(): samples.update(counts)
    lines += ['',f"Public questions: **{total['answered']}/{sum(total.values())} answered**, {sum(total.values())-total['answered']} abstentions. Samples: {samples['answered']}/{sum(samples.values())} answered. These are coverage diagnostics only; public accuracy is unknown.", '',
        'Predicted public types (label-free): `'+json.dumps(public['predicted_types'],sort_keys=True)+'`. Full per-shop question/sample reasons: `artifacts/task13/public_stats.json`.', '',
        '## Cloud regeneration needed','',
        '- Price effects lacking valid explicit windows or identifying the date by the first price rise: qty_sold_base + compare_to price_increase, n and optional new_price. Stored anchored date ranges can replay; invented dates/counts require regeneration.',
        '- Numeric month/week/day series (old→new or explicitly reversed): series. Arbitrary stated periods, COD then cash and other payment/measure breakdowns: ordered outputs. Grouped month labels cannot stand in for numeric lists.',
        '- Inventory whole/remainder questions whose old plan is a scalar/table: stock_in_big_units + list. Existing correct plans replay.',
        '- MTD/MoM/QoQ/YoY/Tết and afternoon-versus-morning questions with absent/reversed/malformed target or baseline: compare_to with the appropriate kind. Correct existing windows replay without generation.',
        '- Filter-only and expiry lists whose old plans omit sorting/grouping/top-k, and named rankings that request accompanying values: regenerate rank.by=code or correct measure/group/rank and table output. Correct base-quantity popularity plans benefit immediately.', '',
        'No local LLM calls were made. Regeneration is for cloud execution by the task owner.', '',
        '## Reproduction and verification','',
        '`bash scripts/task13_replay.sh` copies identical TASK 12 specs (SHA-256 recorded), re-executes train, votes, fits train/group-OOF calibration, then sequentially re-executes public and applies the train fit. `.venv/bin/python -m scripts.task13_report` writes this report and diagnostic JSON. Originals remain unchanged.', '',
        'Full suite: 198 tests passed with `.venv/bin/python -m unittest discover -s tests`; see `artifacts/task13/tests.log`. The existing suite includes synthetic evaluator fixtures in temporary directories; those do not access the released public set. Synthetic regressions cover clipped partial periods, full-month targets, WTD/YTD, price-rise windows with cancelled/returned orders, shifts/Tết, ordered numeric outputs, inventory remainder, expiry dedup, code ties, base-quantity popularity, structured-baseline replay and conservative calibration strata.', '',
        'Execution source hashes are in `artifacts/task13/source_hashes.json`; `optional_guard.json` records a final validation guard affecting only new compare_to plans. None of the 20,000 stored samples uses that construct, so their replay branch is unchanged.', '',
        'Commit/bundle details: `artifacts/task13/commit.txt`. A portable recovery bundle is `artifacts/task13/task13.bundle`. Replay outputs and diagnostics remain under ignored artifacts paths.']
    (ROOT/'docs/TASK_13_results.md').write_text('\n'.join(lines)+'\n')


if __name__=='__main__': main()
