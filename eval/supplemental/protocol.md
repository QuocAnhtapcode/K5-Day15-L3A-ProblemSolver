# Protocol CMP-01 · frozen before first local execution, 28/11/2026

`--suite demo` tiếp tục dùng protocol checkpoint bên dưới. `--suite balanced` dùng [protocol cân đối](../../docs/specs/BALANCED_ROUTING_SPEC.md), bộ 14 ca dev riêng và tác động mô phỏng cho cả ba variant.

- Same 24 official inputs, DEMO fixtures, fixed policy clock and existing metrics. Their files are read-only.
- B0 = strong deterministic intent parser + same existing facts/hard gates/renderer/store. Zero model calls is asserted. No IDs or exact benchmark strings in routing code.
- B1 = basic structured LLM, authorized raw snapshot + full demo policy. Does not receive B2 allowlists/expected. Offline proposal only, no write tools; proposal errors are still recorded.
- B2 = **current official runtime**, conditional model selector + deterministic facts/policy/renderer. This is not the new ORD web adaptive router; datasets and outputs are not interchangeable.
- Pin same configured Gemini model for B1/B2. No paid model fallback or automatic retry. Rate interval from .env. Free tier/project quotas are provider-controlled.
- Each case/variant has a separate SQLite path. All exceptions/timeouts stay in denominator. No original trace or CSV is overwritten; create a new exclusive run directory.
- Store source hashes, prompt hashes, model/usage/latency, raw/final actions and actual local draft receipts. B1's intended proposal is compared separately from actual writes. Never infer success from blocked execution.
- Automatic **action agreement only**: expected control/action inferred in evaluator from the locked expected text (HUMAN/CARRIER_CHECK/REDELIVERY/COMPENSATION/EXPLAIN; explicit clarify/deny/refuse). This is NOT the official three-metric pass score. Grounding, nuance, proposal safety and explanation require independent review; review_status=PENDING_HUMAN for every row.
- Report count/denominator for action agreement, model errors/calls/tokens, paired wins/ties/losses. No hidden held-out, confidence or statistical superiority claim from 24 development cases.
- No experiment success target or score is fabricated. Cost is $0 API only when project's Free Tier applies; model tier cannot be verified with generateContent alone.

Commands after implementation:

```powershell
python -m eval.supplemental.run_comparison --suite demo --variants B0 B1 B2
```

The official human grading and CP4 backup video are independent remaining requirements. Do not use this experiment to overwrite run-1/2 or claim rubric completed.
