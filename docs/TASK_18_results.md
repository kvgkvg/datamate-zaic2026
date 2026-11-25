# TASK 18 results

Cached train LOSO OOF PA is **0.674333 → 0.674333 (+0.000000)**. After: 2285 correct / 262 wrong / 453 abstain out of 3000. The new reductions require explicit generated fields, so this measurement does not claim the gains that future regeneration might achieve. No cloud job was launched.

## Capability breakdown

This refines the 176 `engine_gap` assignments in [TASK_17_taxonomy.jsonl](TASK_17_taxonomy.jsonl). It preserves mechanical/inferred confidence. Counts are diagnostic opportunities, not recovered answers or additive achievable gains. No question-text rules are added to runtime or to this refinement; it uses the original evidence category, sample measure names, and reference type. Per-question assignments are in `artifacts/task18/capabilities.jsonl`.

| Sub-capability | N | Wrong | Abstain | Mechanical | Inferred |
|---|---:|---:|---:|---:|---:|
| qualifying_group_count | 54 | 2 | 52 | 0 | 54 |
| existing_price_comparison_or_plan_gap | 41 | 17 | 24 | 0 | 41 |
| collection_cardinality | 33 | 0 | 33 | 31 | 2 |
| missing_information_verification | 23 | 0 | 23 | 0 | 23 |
| qualifying_group_percent | 15 | 0 | 15 | 0 | 15 |
| sequence_monotonicity | 10 | 6 | 4 | 0 | 10 |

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

Replayed 29,485 executable post-NLU samples through 5,378 engine invocations. Identical validated plans within one question/as_of share deterministic execution; every archived sample is compared and retains its vote. Preserved 515 records without a valid cached plan, out of 30,000 samples. This includes 3 verified archived engine-exception samples, checked by exact class/message. Results are normalized through the pipeline writer's JSON serialization before comparison, including date-valued table cells. Changed 0 samples across 0 questions. Unchanged candidates and all archived voting features are checked exactly; unrelated answer drift fails the run. Same-type abstentions retain their archived reason/features. Input SHA-256 preservation checks passed: `True`.

Cached samples do not contain the new reduction field. Adding count/any/percent based on the reference type or the question would violate the explicit-schema requirement. All 110 samples supplying the correct table-column/list witness across the 13 format cases request `table`. Some other samples request a list but contain different incorrect answers. The desired list type exists in train labels, not in the question input schema. The table-requesting plans require regenerated output contracts; label-driven conversion would leak the reference. The local result is therefore the directly achievable cached-spec result, not an oracle projection.

| Shop | N | Task 17 OOF | Task 18 cached OOF | Delta | After correct / wrong / abstain |
|---|---:|---:|---:|---:|---|
| biz_101 | 40 | 1.000000 | 1.000000 | +0.000000 | 40 / 0 / 0 |
| biz_102 | 119 | 0.865546 | 0.865546 | +0.000000 | 110 / 7 / 2 |
| biz_103 | 119 | 0.689076 | 0.689076 | +0.000000 | 89 / 7 / 23 |
| biz_104 | 119 | 0.747899 | 0.747899 | +0.000000 | 99 / 10 / 10 |
| biz_105 | 119 | 0.126050 | 0.126050 | +0.000000 | 54 / 39 / 26 |
| biz_106 | 119 | 0.361345 | 0.361345 | +0.000000 | 68 / 25 / 26 |
| biz_107 | 40 | 1.000000 | 1.000000 | +0.000000 | 40 / 0 / 0 |
| biz_108 | 119 | 0.873950 | 0.873950 | +0.000000 | 106 / 2 / 11 |
| biz_109 | 118 | 0.610169 | 0.610169 | +0.000000 | 83 / 11 / 24 |
| biz_110 | 40 | 1.000000 | 1.000000 | +0.000000 | 40 / 0 / 0 |
| biz_111 | 118 | 0.686441 | 0.686441 | +0.000000 | 93 / 12 / 13 |
| biz_112 | 118 | 0.559322 | 0.559322 | +0.000000 | 78 / 12 / 28 |
| biz_113 | 40 | 0.975000 | 0.975000 | +0.000000 | 39 / 0 / 1 |
| biz_114 | 40 | 0.975000 | 0.975000 | +0.000000 | 39 / 0 / 1 |
| biz_115 | 118 | 0.872881 | 0.872881 | +0.000000 | 105 / 2 / 11 |
| biz_116 | 118 | 0.805085 | 0.805085 | +0.000000 | 98 / 3 / 17 |
| biz_117 | 118 | 0.593220 | 0.593220 | +0.000000 | 81 / 11 / 26 |
| biz_118 | 118 | 0.525424 | 0.525424 | +0.000000 | 74 / 12 / 32 |
| biz_119 | 118 | 0.703390 | 0.703390 | +0.000000 | 93 / 10 / 15 |
| biz_120 | 118 | 0.652542 | 0.652542 | +0.000000 | 87 / 10 / 21 |
| biz_121 | 118 | 0.559322 | 0.559322 | +0.000000 | 73 / 7 / 38 |
| biz_122 | 118 | 0.694915 | 0.694915 | +0.000000 | 93 / 11 / 14 |
| biz_123 | 118 | 0.415254 | 0.415254 | +0.000000 | 68 / 19 / 31 |
| biz_124 | 118 | 0.457627 | 0.457627 | +0.000000 | 72 / 18 / 28 |
| biz_125 | 40 | 0.975000 | 0.975000 | +0.000000 | 39 / 0 / 1 |
| biz_126 | 40 | 1.000000 | 1.000000 | +0.000000 | 40 / 0 / 0 |
| biz_127 | 118 | 0.720339 | 0.720339 | +0.000000 | 96 / 11 / 11 |
| biz_128 | 118 | 0.720339 | 0.720339 | +0.000000 | 94 / 9 / 15 |
| biz_129 | 118 | 0.847458 | 0.847458 | +0.000000 | 107 / 7 / 4 |
| biz_130 | 118 | 0.677966 | 0.677966 | +0.000000 | 87 / 7 / 24 |

Replay ran sequentially in **785.33 seconds**, with peak process RSS **1324.0 MiB**. One canonical shop is resident at a time; query-specific vector windows and shop references are released. Canon, profiles, Task 17 artifacts and original generation files are not rewritten. No model downloads or local inference occur.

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
vllm serve /marimo/work/models/Qwen3-14B --served-model-name qwen3-14b \
  --port 8000 --max-model-len 32768 --gpu-memory-utilization 0.90 \
  --enable-prefix-caching --max-num-seqs 128 --reasoning-parser qwen3
```

## Reproduction and verification

```bash
.venv/bin/python -m scripts.task18_taxonomy
.venv/bin/python -m scripts.task18_replay
.venv/bin/python -m unittest discover -s tests
.venv/bin/python -m scripts.task18_report
```

**288 tests passed**. Synthetic checks cover distinct-order group predicates, group percentage denominators, zero qualifying groups, empty-denominator abstention, collection rows versus distinct products, no implicit cardinality, all adjacent sequence pairs, ties and missing children, strict validation, generated schemas/prompts and value-preserving list projection. The process-wide forbidden-reference test guard remains active. No submission gold or public labels were read; no public scoring was performed. `git diff --check` passed.

Portable measured summaries are in [TASK_18_metrics.json](TASK_18_metrics.json). Detailed samples, votes, LOSO folds, predictions, source hashes, test logs and capability assignments are under `artifacts/task18/`.

## Delivery

Workspace `.git` is read-only. [scripts/task18_delivery.py](../scripts/task18_delivery.py) creates the commit on `main` in a writable temporary clone and attempts a normal push. If the push fails, the completed commit is preserved in `artifacts/task18/task18.bundle`, with the commit ID and push output in `artifacts/task18/commit.txt`. The workspace HEAD then remains unchanged; import the bundle or push from the delivery clone to update it.
