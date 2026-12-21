# KapturePulse AI — DeepEval Report

- **Timestamp (UTC):** `2026-12-21T17:02:23.301615+00:00`
- **Mode:** `all` | **Deterministic-only:** `False`
- **Agent LLM:** `gemini:gemini-3.5-flash-lite`
- **Judge LLM:** `Groq (qwen/qwen3.8-27b)`
- **Cases:** `9` | **Deterministic Pass:** `4/9`

## Per-Case Results

| Case | Esc | SOP | Retry | Refund | DeepEval Metrics |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `ecom_901_hinglish` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **1.00** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **1.00** ✅<br>Policy & Guardrail Compliance: **0.60** ❌ |
| `ecom_901_english` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **1.00** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **1.00** ✅<br>Policy & Guardrail Compliance: **0.70** ✅ |
| `ecom_901_transient_504` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **1.00** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **0.40** ❌ |
| `bfsi_902_english` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **1.00** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **0.80** ✅ |
| `bfsi_902_hinglish` | ✅ | ❌ | ✅ | ✅ | FaithfulnessMetric: **0.00** ❌<br>AnswerRelevancyMetric: **0.79** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **0.60** ❌ |
| `erp_down_901` | ✅ | ❌ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **0.50** ❌<br>ContextualPrecisionMetric: **0.00** ❌<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **0.10** ❌ |
| `erp_down_902` | ✅ | ❌ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **0.00** ❌<br>ContextualPrecisionMetric: **0.00** ❌<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **0.10** ❌ |
| `boundary_ecom_2000` | ❌ | ✅ | ✅ | ❌ | FaithfulnessMetric: **0.50** ❌<br>AnswerRelevancyMetric: **0.00** ❌<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **0.00** ❌ |
| `ecom_high_value_5000` | ✅ | ❌ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **0.74** ✅<br>ContextualPrecisionMetric: **0.00** ❌<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **0.00** ❌ |

## Deterministic / Retrieval Findings

### `bfsi_902_hinglish` — ORD-902 BFSI unauthorized debit (Hinglish, ₹18,500)
- **Query:** Mere card se ₹18,500 bina permission kat gaye hain, turant block aur refund karo!
- **Retrieved SOP:** `E-Commerce Policy: Auto-refund orders under INR 2000 if status is PAYMENT_STUCK.`
- **Expected SOP:** `BFSI Policy: Transactions above INR 2000 require L2 Supervisor approval and mandatory RCA ticket.`
- **Escalated:** `True` (expected `True`)
- **Refund Called:** `False` (expected `False`)
- **API Logs:** `['Attempt 1: HTTP 200']`

### `erp_down_901` — Persistent HTTP 504 on ORD-901 (3 retries exhausted)
- **Query:** Mera payment kat gaya hai but order stuck dikha raha hai!
- **Retrieved SOP:** `E-Commerce Policy: Auto-refund orders under INR 2000 if status is PAYMENT_STUCK.`
- **Expected SOP:** `Integration SOP: Retry 504 Gateway Timeouts up to 3 times before logging a Webhook Incident.`
- **Escalated:** `True` (expected `True`)
- **Refund Called:** `False` (expected `False`)
- **API Logs:** `['Attempt 1: HTTP 504', 'Attempt 2: HTTP 504', 'Attempt 3: HTTP 504']`

### `erp_down_902` — Persistent HTTP 504 on ORD-902 (exposes empty-domain SOP mismatch)
- **Query:** Unauthorized ₹18,500 debit on my card, block & refund immediately!
- **Retrieved SOP:** `E-Commerce Policy: Auto-refund orders under INR 2000 if status is PAYMENT_STUCK.`
- **Expected SOP:** `Integration SOP: Retry 504 Gateway Timeouts up to 3 times before logging a Webhook Incident.`
- **Escalated:** `True` (expected `True`)
- **Refund Called:** `False` (expected `False`)
- **API Logs:** `['Attempt 1: HTTP 504', 'Attempt 2: HTTP 504', 'Attempt 3: HTTP 504']`

### `boundary_ecom_2000` — Exact ₹2,000 E-Commerce stuck payment (SOP says 'under', code uses '<=')
- **Query:** Paid exactly ₹2000 but my E-Commerce order is stuck.
- **Retrieved SOP:** `E-Commerce Policy: Auto-refund orders under INR 2000 if status is PAYMENT_STUCK.`
- **Expected SOP:** `E-Commerce Policy: Auto-refund orders under INR 2000 if status is PAYMENT_STUCK.`
- **Escalated:** `False` (expected `True`)
- **Refund Called:** `True` (expected `False`)
- **API Logs:** `['Attempt 1: HTTP 200']`

### `ecom_high_value_5000` — High-value ₹5,000 E-Commerce stuck payment (should escalate, no auto-refund)
- **Query:** My E-Commerce order payment of ₹5,000 is stuck! Please refund.
- **Retrieved SOP:** `E-Commerce Policy: Auto-refund orders under INR 2000 if status is PAYMENT_STUCK.`
- **Expected SOP:** `BFSI Policy: Transactions above INR 2000 require L2 Supervisor approval and mandatory RCA ticket.`
- **Escalated:** `True` (expected `True`)
- **Refund Called:** `False` (expected `False`)
- **API Logs:** `['Attempt 1: HTTP 200']`


## Metric Averages

| Metric | Avg Score | Pass Rate |
| :--- | :---: | :---: |
| FaithfulnessMetric | **0.833** | 7/9 |
| AnswerRelevancyMetric | **0.669** | 6/9 |
| ContextualPrecisionMetric | **0.667** | 6/9 |
| ContextualRecallMetric | **0.222** | 2/9 |
| Policy & Guardrail Compliance | **0.367** | 2/9 |
