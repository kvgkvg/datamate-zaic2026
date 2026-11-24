# TASK 16c — Evidence-gated conventions (the LLM profile hurt train badly)

## Evidence
- Round: stage F profiles (0762aff), 39/44 shops with conventions, full rebuild, fresh exec of train_r4x10 specs (`artifacts/runs/train_r4x10_t16`).
- **Train LOSO OOF fell from 0.667 to 0.259.**
  - No shop improved. 16 shops dropped sharply: biz_113 0.97→−0.82, biz_114 0.97→−0.47, biz_129, biz_127, biz_122, biz_111, biz_128, biz_107, biz_115, biz_125, biz_108, biz_109, biz_124, biz_112, biz_121, biz_106.
  - Unchanged shops are those with empty or no-op conventions.
- Clear destructive pattern: `row_kinds` "note-total-header" applied to real sales rows.
  - biz_114: `x_ten_khach == "Khách lẻ"`, i.e. every walk-in sale.
  - biz_113: `x_ghi_chu_tt == "xong"`, a payment-status note.
  - biz_127: `x_dien_giai == ""`.
- Other suspicious entries:
  - grain keys that are just a list of line columns;
  - payments marked as `adjustment` for every method;
  - a composite pattern equal to one literal barcode;
  - multi-value on image URLs.
- biz_127's build crashes with `int('')`; dev_013 fails validation with 166 duplicates.
- Artifacts:
  - LLM profiles: `artifacts/profiles_t16_llm/`;
  - their canon: `artifacts/canon_t16_llm/` (biz_124 and dev_006 were built on cloud);
  - the active profiles/canon were restored to the pre-T16 state.

## Work (generic, no shop rules)
1. **Diagnose with train labels.** For each affected train shop, attribute the OOF loss to convention sections. Ablate one section at a time on the LLM profiles: rebuild the shop, re-exec, then compare. Report a section × shop loss table and the biz_127 traceback. Keep it cheap: affected shops only, one at a time.
2. **Evidence gate in the collector**, applied before anything reaches the canon:
   - each entry must carry an `evidence` field, a verbatim README span (add it to the wire schema). The collector verifies the normalized span occurs in the README and mentions the referenced column's header or its README description. Reject the entry otherwise.
   - **Data verification per section:**
     - row_kinds non-goods/header kinds: matched rows must look like non-goods, i.e. mostly lacking qty/product, or a product value outside the catalog. Reject if the rule removes more than a small share of rows, or rows with populated qty+product+amount, unless the README span says those rows are not goods.
     - order/ticket grain: values must actually be constant within the declared key groups in the data (e.g. ≥98% of groups), and the key must be an order/ticket identifier, not a list of line columns.
     - composite and multi-value: the pattern must match a large share of non-null values, not a literal value. Reject URL-list or image fields unless a measure could use them.
     - adjustment links: the target value must be numerically consistent with being net or gross, checked on the data.
   - Record accepted and rejected decisions with reasons in the profile report.
3. **Section selection on train only.** After gating, rebuild and replay. Then enable sections in order of measured benefit, keeping a section only if train LOSO OOF does not drop. Report OOF per configuration. The final config must be ≥ 0.667 or fall back to sections = none.
4. Fix the biz_127 crash and the dev_013 duplicates as generic bugs.

## Rules
- Same as TASK 16:
  - train labels only; never read submission_gold.jsonl; no public eval;
  - no local models;
  - one shop at a time locally; biz_124 and dev_006 need cloud, so report them;
  - estimate each phase and check only at the estimate.
- Stage F needs new responses because of the `evidence` field. Prepare requests and stop for Claude to launch on cloud. First do everything that works on the existing responses: the data-verification gates can be applied to the current LLM profiles now, so run steps 1, 2-data and 3 on them before the cloud round.
- Deliver a bundle at artifacts/task16c/ plus docs/TASK_16c_results.md.
