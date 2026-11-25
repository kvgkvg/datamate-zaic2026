"""Write the Task 18 report from measured cached replay, never predicted gains."""
import json
from pathlib import Path
import re
from scripts.common import ROOT
from scripts.task18_taxonomy import audit


def main():
    out = ROOT/'artifacts/task18'
    taxonomy = audit()
    replay = json.loads((out/'replay/replay.json').read_text())
    log = (out/'tests.log').read_text()
    tests = re.search(r'Ran (\d+) tests in ([\d.]+)s\s+OK',log)
    if not tests: raise ValueError('Required full suite must pass before reporting')
    metrics = dict(taxonomy=taxonomy,replay=replay,tests=int(tests[1]),cloud_launched=False)
    (ROOT/'docs/TASK_18_metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    old, new = replay['before'], replay['after']
    receipts = replay['receipts']
    text = f'''# TASK 18 results

Cached train LOSO OOF PA is **{old['pa']:.6f} → {new['pa']:.6f} ({new['pa']-old['pa']:+.6f})**. After: {new.get('correct',0)} correct / {new.get('wrong',0)} wrong / {new.get('abstain',0)} abstain out of {new['n']}. The new reductions require explicit generated fields, so this measurement does not claim the gains that future regeneration might achieve. No cloud job was launched.

## Capability breakdown

This refines the 176 `engine_gap` assignments in [TASK_17_taxonomy.jsonl](TASK_17_taxonomy.jsonl). It preserves mechanical/inferred confidence. Counts are diagnostic opportunities, not recovered answers or additive achievable gains. No question-text rules are added to runtime or to this refinement; it uses the original evidence category, sample measure names, and reference type. Per-question assignments are in `artifacts/task18/capabilities.jsonl`.

| Sub-capability | N | Wrong | Abstain | Mechanical | Inferred |
|---|---:|---:|---:|---:|---:|
'''
    for name,counts in sorted(taxonomy['capabilities'].items(),key=lambda item:-item[1]['n']):
        text += f"| {name} | {counts['n']} | {counts.get('wrong',0)} | {counts.get('abstain',0)} | {counts.get('mechanical',0)} | {counts.get('inferred',0)} |\n"
    text += '''
The original inferred group-predicate bucket contains 112 cases. Structured measure evidence separates 41 price-change comparisons, for which the existing `qty_sold_base` comparison machinery already exists, and two expiry collection counts. Its remaining group gaps are 54 counts and 15 percentages. The 31 mechanically witnessed unsold-product counts plus the two inferred expiry cases make 33 collection cardinality cases. The 23 missing-information cases remain unresolved; an execution failure cannot establish that information is absent from every source.

## Implemented behavior

`QuerySpec.reduction` is optional and has closed operations:

- `count`: number of collection rows, or groups surviving the aggregate `threshold`. Collection `distinct_by` explicitly counts unique recorded field values, such as products across multiple lots.
- `any`: whether a collection or qualifying group set is nonempty, returning a boolean.
- `percent`: 100 × qualifying groups / all observed non-null groups in the same period and filters, before the aggregate threshold. An empty denominator abstains. This differs from the existing measure-value `share_of_total` operation.
- `increasing` / `decreasing`: strict comparison of every adjacent pair of scalar `outputs` or an ascending chronological `series`. At least two values are required; child failures propagate.

Group reductions retain existing grouping universes: observed customers/products/dates, excluding null keys. They do not manufacture inactive catalogue members or zero-activity calendar dates. `order_count` per product counts distinct invoices through existing product-filter execution, so repeated product lines cannot inflate the predicate. Collection cardinality precedes display-name deduplication, label projection and rounding; counting products across lots requires explicit `distinct_by=product`.

Validation rejects wrong output types, unknown reduction operations/fields, scalar reductions, ranking/comparison combinations, percentage plans without groups and a threshold, and invalid sequence combinations. An omitted reduction preserves old semantics, even when a collection requests numeric output. There are no new keyword or phrase rules on question text, shop-specific exceptions, entity constants, dates, thresholds or answer values in execution.

The table-to-list adapter projects the explicitly selected single `output.columns` column, or the first table column by default, preserving row order, duplicates and values. It checks column existence and row shape, including empty tables. It runs only for requested `output.type=list`; it never changes a plan that requests a table. Existing grouped list output continues to return ordered group labels.

The NLU schema comes directly from the updated QuerySpec, including the closed reduction object. `pipeline/prompt.py` describes operations, output contracts, aggregate predicate examples, percentage denominators and sequence ordering. The multi-value syntax adapter now preserves explicitly requested boolean sequence reductions. Typed NLU cleanup preserves conflicting fields on explicit reduction plans so validation can reject them. Existing keyword and phrase rules are unchanged.

## Cached samples and LOSO OOF

The baseline is Task 17's post-fix cached replay. Its fixed calibration family is `type_provenance_entity`; refitting LOSO thresholds must reconstruct its archived predictions exactly before scoring Task 18. Every new fold trains thresholds on the other shops only. The family is not reselected. Train-driven capability selection still carries selection optimism.

'''
    text += f"Replayed {sum(r['executed'] for r in receipts):,} executable post-NLU samples through {sum(r['engine_invocations'] for r in receipts):,} engine invocations. Identical validated plans within one question/as_of share deterministic execution; every archived sample is compared and retains its vote. Preserved {sum(r['preserved_parse_failures'] for r in receipts):,} records without a valid cached plan, out of {sum(r['samples'] for r in receipts):,} samples. This includes {sum(r['reproduced_engine_exceptions'] for r in receipts)} verified archived engine-exception samples, checked by exact class/message. Results are normalized through the pipeline writer's JSON serialization before comparison, including date-valued table cells. Changed {sum(r['changed_samples'] for r in receipts)} samples across {sum(r['changed_questions'] for r in receipts)} questions. Unchanged candidates and all archived voting features are checked exactly; unrelated answer drift fails the run. Same-type abstentions retain their archived reason/features. Input SHA-256 preservation checks passed: `{replay['originals_unchanged']}`.\n\n"
    text += '''Cached samples do not contain the new reduction field. Adding count/any/percent based on the reference type or the question would violate the explicit-schema requirement. All 110 samples supplying the correct table-column/list witness across the 13 format cases request `table`. Some other samples request a list but contain different incorrect answers. The desired list type exists in train labels, not in the question input schema. The table-requesting plans require regenerated output contracts; label-driven conversion would leak the reference. The local result is therefore the directly achievable cached-spec result, not an oracle projection.

| Shop | N | Task 17 OOF | Task 18 cached OOF | Delta | After correct / wrong / abstain |
|---|---:|---:|---:|---:|---|
'''
    for shop,row in replay['per_shop'].items():
        a,b = row['before'],row['after']
        text += f"| {shop} | {b['n']} | {a['pa']:.6f} | {b['pa']:.6f} | {row['delta']:+.6f} | {b.get('correct',0)} / {b.get('wrong',0)} / {b.get('abstain',0)} |\n"
    text += f'''
Replay ran sequentially in **{replay['elapsed_s']:.2f} seconds**, with peak process RSS **{max(r['peak_process_rss_mib'] for r in receipts):.1f} MiB**. One canonical shop is resident at a time; query-specific vector windows and shop references are released. Canon, profiles, Task 17 artifacts and original generation files are not rewritten. No model downloads or local inference occur.

The final measured run holds a nonblocking process lock to prevent overlapping replays. An earlier restart remained active in a separate tool PID namespace, causing two runs to overlap; both sessions were stopped and their mixed outputs were quarantined under `artifacts/task18/invalid_overlap/`. Those outputs are excluded from all reported metrics. The final clean run releases cached answers, including exception tracebacks that can retain shop references, before loading the next shop.

## Cloud regeneration handoff

Claude launches [scripts/task18_cloud.py](../scripts/task18_cloud.py), from the updated checkout beneath `/marimo/work`. Required inputs are the existing train data, canon/profiles/inventory, train exemplar bank, a ready vLLM server exposing **Qwen/Qwen3-14B** as `qwen3-14b`, and `GH_TOKEN` in the cloud environment. The script checks readiness once and does not poll. It performs train-only regeneration with 10 samples, thinking off, max_tokens 2048, concurrency 32 and leave-shop-out retrieval; execution uses one shop at a time. It fits the same fixed LOSO calibration family, saves all samples/predictions/folds and per-shop metrics, then self-uploads a timestamped archive to **release 454238327**. Pipeline failures also produce an uploaded diagnostic archive when GitHub remains reachable. No cloud code was executed during this task.

Estimated cloud duration: **90–150 minutes** with ready server and staged inputs (approximately 60–110 minutes generation and 20–40 minutes execution/scoring/upload); hardware, guided decoding and network throughput can change this. Model/server setup and input transfer are additional. This is an estimate, not a measured result.

```bash
# On the cloud only, after Claude starts the existing Qwen3-14B vLLM server:
cd /marimo/work/zaic/datamate
python -m scripts.task18_cloud
```

The existing server startup command, if needed before launch, is:

```bash
vllm serve /marimo/work/models/Qwen3-14B --served-model-name qwen3-14b \\
  --port 8000 --max-model-len 32768 --gpu-memory-utilization 0.90 \\
  --enable-prefix-caching --max-num-seqs 128 --reasoning-parser qwen3
```

## Reproduction and verification

```bash
.venv/bin/python -m scripts.task18_taxonomy
.venv/bin/python -m scripts.task18_replay
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m scripts.task18_report
```

**{tests[1]} tests passed**. Synthetic checks cover distinct-order group predicates, group percentage denominators, zero qualifying groups, empty-denominator abstention, collection rows versus distinct products, no implicit cardinality, all adjacent sequence pairs, ties and missing children, strict validation, generated schemas/prompts and value-preserving list projection. The process-wide forbidden-reference test guard remains active. No submission gold or public labels were read; no public scoring was performed. `git diff --check` passed.

Portable measured summaries are in [TASK_18_metrics.json](TASK_18_metrics.json). Detailed samples, votes, LOSO folds, predictions, source hashes, test logs and capability assignments are under `artifacts/task18/`.

## Delivery

Workspace `.git` is read-only. [scripts/task18_delivery.py](../scripts/task18_delivery.py) creates the commit on `main` in a writable temporary clone and attempts a normal push. If the push fails, the completed commit is preserved in `artifacts/task18/task18.bundle`, with the commit ID and push output in `artifacts/task18/commit.txt`. The workspace HEAD then remains unchanged; import the bundle or push from the delivery clone to update it.
'''
    (ROOT/'docs/TASK_18_results.md').write_text(text)


if __name__=='__main__': main()
