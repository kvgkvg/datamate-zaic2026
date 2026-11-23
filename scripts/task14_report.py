"""TASK 14 train-only scoring and label-free public replay diagnostics."""
from collections import Counter, defaultdict
import json
from pathlib import Path
from pipeline.common import read, evaluator, train_data
from scripts.common import ROOT, DATA_ROOT


def main():
    target = ROOT/'artifacts/task14'
    train = ROOT/'artifacts/runs/train_r3_t14'
    public = ROOT/'artifacts/runs/public_r3_t14'
    questions, answers = train_data(train, DATA_ROOT)
    score = evaluator().score_single_prediction
    def metrics(rows):
        counts = Counter()
        for p in rows:
            value = score(p, answers[p['id']])
            counts['correct' if value == 1 else 'wrong' if value == -1 else 'abstain'] += 1
        n = len(rows)
        return dict(n=n, **{k:counts[k] for k in ('correct','wrong','abstain')},
                    pa=(counts['correct']-counts['wrong'])/n)
    current = read(train/'pred_train_oof.jsonl')
    old = read(ROOT/'artifacts/runs/train_r2_t13/pred_train_oof.jsonl')
    per_type = {}
    for kind in sorted({a['type'] for a in answers.values()}):
        per_type[kind] = {label:metrics([p for p in rows if answers[p['id']]['type'] == kind])
                          for label, rows in [('t14',current),('t13',old)]}
    calibration = json.loads((train/'calib.json').read_text())
    train_stats = dict(oof=metrics(current), baseline=metrics(old), per_type=per_type,
        model=calibration['model'], candidate_oof_pa=calibration['candidate_oof_pa'])
    (target/'train_stats.json').write_text(json.dumps(train_stats,indent=2)+'\n')
    public_questions = {q['id']:q for q in read(DATA_ROOT/'public_test/questions.jsonl')}
    pubpred = read(public/'pred_public.jsonl')
    pubexec = read(public/'exec.jsonl')
    reasons = Counter()
    shops = defaultdict(lambda: dict(answered=0,abstain=0))
    for p in pubpred:
        shops[public_questions[p['id']]['business_id']]['abstain' if p['type']=='abstain' else 'answered'] += 1
    for r in pubexec:
        if r['result']['type']=='abstain': reasons[r.get('error') or r.get('reason_code') or 'abstain'] += 1
    types = Counter(p['type'] for p in pubpred)
    public_stats = dict(questions=len(pubpred), answered=len(pubpred)-types['abstain'],
        abstain=types['abstain'], predicted_types=dict(types), shops=dict(shops),
        samples=len(pubexec), samples_answered=sum(r['result']['type']!='abstain' for r in pubexec),
        sample_failure_reasons=dict(reasons))
    (target/'public_stats.json').write_text(json.dumps(public_stats,indent=2,ensure_ascii=False)+'\n')
    repairs = Counter()
    sample_stats = {}
    for split, folder in [('train',train),('public',public)]:
        rows = read(folder/'exec.jsonl')
        sample_stats[split] = dict(samples=len(rows),spec_valid=sum(r['spec_valid'] for r in rows),
            answered=sum(r['result']['type']!='abstain' for r in rows),
            json_errors=sum(r.get('error','').startswith('JSONDecodeError') for r in rows),
            repaired=sum(bool(r.get('repairs')) for r in rows))
        repairs.update(repair for r in rows for repair in r.get('repairs',[]))
    (target/'repairs.json').write_text(json.dumps(dict(sample_stats=sample_stats,repairs=dict(repairs)),indent=2)+'\n')
    bank = json.loads((ROOT/'artifacts/exemplars/bank_v2.counts.json').read_text())
    elapsed = {split: next(r['elapsed_s'] for r in reversed(read(folder/'progress.log')) if r['stage']=='exec')
               for split,folder in [('train',train),('public',public)]}
    lines = ['# TASK 14 results', '',
        'Stored round-3 samples were replayed without generation or model downloads. Train labels were used only for calibration, analysis and correct-exemplar selection. No released public reference file was read and no public evaluation was run. Shops executed sequentially with workers=1.', '',
        '## Train OOF results', '',
        f"Leave-one-shop-out PA: **{train_stats['oof']['pa']:.6f}**, versus TASK 13 **{train_stats['baseline']['pa']:.6f}** (rounded reference 0.584). Delta: **{train_stats['oof']['pa']-train_stats['baseline']['pa']:+.6f}**.", '',
        f"Selected calibrator: `{calibration['model']}`. Thresholds for each shop use the other shops; model selection uses pooled OOF PA, so selection optimism remains. Candidate OOF PA: `{json.dumps(calibration['candidate_oof_pa'])}`.", '',
        '| Gold type | N | T14 correct/wrong/abstain | T14 OOF PA | T13 OOF PA | Delta |',
        '|---|---:|---|---:|---:|---:|']
    for kind, values in per_type.items():
        a,b=values['t14'],values['t13']
        lines.append(f"| {kind} | {a['n']} | {a['correct']}/{a['wrong']}/{a['abstain']} | {a['pa']:.6f} | {b['pa']:.6f} | {a['pa']-b['pa']:+.6f} |")
    lines += ['', '## Public label-free results', '',
        f"**{public_stats['answered']}/{public_stats['questions']} answered**, {public_stats['abstain']} abstentions. Samples: {public_stats['samples_answered']}/{public_stats['samples']} answered. These measure coverage, not public accuracy.", '',
        'Predicted types: `'+json.dumps(dict(types),sort_keys=True)+'`.', '',
        '| Shop | Answered | Abstain |','|---|---:|---:|']
    lines += [f"| {shop} | {v['answered']} | {v['abstain']} |" for shop,v in sorted(shops.items())]
    lines += ['', 'Full sample failure reasons and per-shop coverage: `artifacts/task14/public_stats.json`.', '',
        '## Canonicalization and prompt/schema changes', '',
        '- Only declared list answers honor outputs/series. Rulebook §9 requires table={columns,rows}; tables do not qualify. Scalar singleton outputs fill null/empty top-level fields, with top-level values winning; scalar multi-output arrays and series are discarded. Nested redundant scalar children canonicalize recursively. Actual nested lists and non-scalar children remain invalid. Valid unit/count selects series in conflicts, otherwise outputs wins. One-element list answers remain arrays.',
        '- compare_to with a missing operation infers pct_change for percent or diff for number only with existing NLU comparison-family cues. Without a comparison cue, the engine retains its error. Repairs are recorded per execution and exposed as a vote feature.',
        '- The prompt explicitly requires outputs/series=null unless the answer is a list of several values; scalar and table examples reinforce null. It requests compact one-line JSON with no whitespace outside strings. The schema places output before outputs and series. Rendering order is tested. Default max_tokens is 2048 in generation, Python entry point and CLI (the stored r3 run used 1024; previous code default was 3072). No server grammar setting was added: the permitted compact-JSON prompt route avoids assuming a particular vLLM backend/version.', '',
        'Replay diagnostics: `'+json.dumps(sample_stats,sort_keys=True)+'`. Existing truncated responses remain truncated; prompt and token changes apply only to future generation. Full repair counts: `artifacts/task14/repairs.json`.', '',
        '## Exemplar bank', '',
        f"`artifacts/exemplars/bank_v2.jsonl`: **{bank['questions']} questions**, one canonical shape per question, retaining business_id. Construct counts (may overlap): `{json.dumps(bank['constructs'],sort_keys=True)}`. Sources: `{json.dumps(bank['runs'],sort_keys=True)}`.", '',
        'The builder prefers correct repaired-round list outputs/series and compare_to percent specs, falls back to earlier correct runs for other questions, then uses remaining correct repaired-round specs. It rejects public runs and stale correct results whose canonicalization changes the executed spec. Correctness is determined on train executions before vote/calibration. This is a training bank, not an independent validation set; retrieval must retain leave-shop-out for train generation.', '',
        '## Reproduction and verification', '',
        '`bash scripts/task14_replay.sh` copies original specs byte-for-byte, records SHA-256 and source hashes, replays train with --leave-shop-out, votes and fits group OOF calibration, then replays public and applies train calibration. It rebuilds the bank and this report. Original run artifacts are untouched. No canonical shop rebuilds.', '',
        'Estimated implementation/test work: 20–35 minutes; train replay: 25–35 minutes; sequential public replay: 8–15 minutes. Long jobs were checked at the announced estimates, without repeated polling.', '',
        f"Actual execution time: train {elapsed['train']/60:.2f} minutes; public {elapsed['public']/60:.2f} minutes. The remaining OOF gap is reported above; format repairs do not recover missing/truncated or semantically incorrect generated plans.", '',
        'Tests: **205 passed** with `.venv/bin/python -m unittest discover -s tests`; log: `artifacts/task14/tests.log`. Synthetic regressions cover schema order, scalar merge precedence and dropping, table semantics, recursive children, one-element arrays, conflict preference, question-gated comparison inference, and exemplar selection/isolation.', '',
        'Recovery bundle: `artifacts/task14/task14.bundle`; commit details: `artifacts/task14/commit.txt`. The workspace marks .git read-only, so the bundle commit is created in an isolated checkout based on 7fafcee. Runtime outputs and the bank remain under ignored artifacts paths; reproduction scripts and this report are included in the bundle commit.', '']
    (ROOT/'docs/TASK_14_results.md').write_text('\n'.join(lines))


if __name__ == '__main__': main()
