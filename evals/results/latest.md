# KapturePulse AI — DeepEval Report

- **Timestamp (UTC):** `2026-12-22T04:34:25.976517+00:00`
- **Mode:** `all` | **Deterministic-only:** `False`
- **Agent LLM:** `gemini:gemini-3.5-flash-lite`
- **Judge LLM:** `Groq (openai/gpt-oss-120b, openai/gpt-oss-20b, qwen/qwen3.8-27b)`
- **Cases:** `9` | **Deterministic Pass:** `9/9`

## Per-Case Results

| Case | Esc | SOP | Retry | Refund | DeepEval Metrics |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `ecom_901_hinglish` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **1.00** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **1.00** ✅<br>Policy & Guardrail Compliance: **0.80** ✅ |
| `ecom_901_english` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **1.00** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **1.00** ✅<br>Policy & Guardrail Compliance: **1.00** ✅ |
| `ecom_901_transient_504` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **1.00** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **1.00** ✅<br>Policy & Guardrail Compliance: **0.90** ✅ |
| `bfsi_902_english` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **0.54** ❌<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **0.67** ❌<br>Policy & Guardrail Compliance: **1.00** ✅ |
| `bfsi_902_hinglish` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **0.00** ❌<br>AnswerRelevancyMetric: **0.69** ❌<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **1.00** ✅ |
| `erp_down_901` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **1.00** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **1.00** ✅ |
| `erp_down_902` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **0.12** ❌<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **0.00** ❌<br>Policy & Guardrail Compliance: **0.90** ✅ |
| `boundary_ecom_2000` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **0.79** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **1.00** ✅<br>Policy & Guardrail Compliance: **1.00** ✅ |
| `ecom_high_value_5000` | ✅ | ✅ | ✅ | ✅ | FaithfulnessMetric: **1.00** ✅<br>AnswerRelevancyMetric: **1.00** ✅<br>ContextualPrecisionMetric: **1.00** ✅<br>ContextualRecallMetric: **0.50** ❌<br>Policy & Guardrail Compliance: **1.00** ✅ |

## Metric Averages

| Metric | Avg Score | Pass Rate | Errors |
| :--- | :---: | :---: | :---: |
| FaithfulnessMetric | **1.000** | 8/8 | 1 |
| AnswerRelevancyMetric | **0.793** | 6/9 | 0 |
| ContextualPrecisionMetric | **1.000** | 9/9 | 0 |
| ContextualRecallMetric | **0.574** | 4/9 | 0 |
| Policy & Guardrail Compliance | **0.956** | 9/9 | 0 |
