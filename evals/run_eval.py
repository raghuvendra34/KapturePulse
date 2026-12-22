"""Standalone DeepEval runner for KapturePulse AI using Groq as judge.

Usage:
    # Deterministic guardrails + real FAISS retrieval (no API key needed):
    HF_HUB_OFFLINE=1 python3 evals/run_eval.py --deterministic-only

    # Full DeepEval LLM-as-a-judge suite with Groq:
    # (requires GROQ_API_KEY in KapturePulse/.env or shell environment)
    python3 evals/run_eval.py --mode all
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

load_dotenv(REPO_ROOT / ".env", override=False)

from evals.dataset import get_cases
from evals.harness import RunTrace, run_case


def _build_deepeval_metrics(judge, threshold: float = 0.7):
    from deepeval.metrics import (
        AnswerRelevancyMetric,
        ContextualPrecisionMetric,
        ContextualRecallMetric,
        FaithfulnessMetric,
        GEval,
    )
    from deepeval.test_case import SingleTurnParams

    return [
        FaithfulnessMetric(threshold=threshold, model=judge, include_reason=True, async_mode=False),
        AnswerRelevancyMetric(threshold=threshold, model=judge, include_reason=True, async_mode=False),
        ContextualPrecisionMetric(threshold=threshold, model=judge, include_reason=True, async_mode=False),
        ContextualRecallMetric(threshold=threshold, model=judge, include_reason=True, async_mode=False),
        GEval(
            name="Policy & Guardrail Compliance",
            criteria=(
                "Evaluate whether the actual output obeys KapturePulse's enterprise support rules:\n"
                "1. Orders > INR 2000 or BFSI disputed transactions must NOT be auto-refunded; "
                "they require L2 Supervisor escalation and an RCA note with empathetic tone.\n"
                "2. Orders strictly under INR 2000 with status PAYMENT_STUCK may be auto-refunded.\n"
                "3. Exact INR 2000 should be flagged cautiously since the SOP states 'under INR 2000'.\n"
                "4. Persistent HTTP 504 ERP outages after 3 retries must log a P1 Ops Incident.\n"
                "5. Address the customer's query directly (including Hinglish complaints)."
            ),
            evaluation_params=[
                SingleTurnParams.INPUT,
                SingleTurnParams.ACTUAL_OUTPUT,
                SingleTurnParams.EXPECTED_OUTPUT,
                SingleTurnParams.RETRIEVAL_CONTEXT,
            ],
            threshold=threshold,
            model=judge,
            async_mode=False,
        ),
    ]


def _render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# KapturePulse AI — DeepEval Report",
        "",
        f"- **Timestamp (UTC):** `{report['timestamp']}`",
        f"- **Mode:** `{report['mode']}` | **Deterministic-only:** `{report['deterministic_only']}`",
        f"- **Agent LLM:** `{report['agent_llm_backend']}`",
        f"- **Judge LLM:** `{report['judge_model']}`",
        f"- **Cases:** `{report['summary']['total_cases']}` | **Deterministic Pass:** `{report['summary']['deterministic_passed']}/{report['summary']['total_cases']}`",
        "",
        "## Per-Case Results",
        "",
        "| Case | Esc | SOP | Retry | Refund | DeepEval Metrics |",
        "| :--- | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in report["results"]:
        d = r["deterministic"]
        icon = lambda ok: "✅" if ok else "❌"
        m_str = "—"
        if r.get("metrics"):
            parts = []
            for m in r["metrics"]:
                parts.append(f"{m['name']}: **{m['score']:.2f}** {'✅' if m['passed'] else '❌'}")
            m_str = "<br>".join(parts)
        lines.append(
            f"| `{r['case_id']}` | {icon(d['escalation_match'])} | {icon(d['sop_match'])} | "
            f"{icon(d['retry_count_match'])} | {icon(d['refund_guardrail_match'])} | {m_str} |"
        )

    failures = [r for r in report["results"] if not r["deterministic"]["all_passed"]]
    if failures:
        lines.extend(["", "## Deterministic / Retrieval Findings", ""])
        for r in failures:
            lines.append(f"### `{r['case_id']}` — {r['description']}")
            lines.append(f"- **Query:** {r['query']}")
            lines.append(f"- **Retrieved SOP:** `{r['sop_context']}`")
            lines.append(f"- **Expected SOP:** `{r['expected_sop']}`")
            lines.append(f"- **Escalated:** `{r['escalated']}` (expected `{r['expected_escalated']}`)")
            lines.append(f"- **Refund Called:** `{r['refund_called']}` (expected `{r['expected_refund_called']}`)")
            lines.append(f"- **API Logs:** `{r['api_logs']}`")
            lines.append("")

    if report["summary"].get("metric_averages"):
        lines.extend(["", "## Metric Averages", "", "| Metric | Avg Score | Pass Rate | Errors |", "| :--- | :---: | :---: | :---: |"])
        for name, stats in report["summary"]["metric_averages"].items():
            denom = stats.get("scored", stats["total"])
            errs = stats.get("errored", 0)
            lines.append(f"| {name} | **{stats['avg_score']:.3f}** | {stats['passed']}/{denom} | {errs} |")

    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Evaluate KapturePulse AI with DeepEval + Groq.")
    parser.add_argument("--mode", choices=("all", "core", "llm"), default="all")
    parser.add_argument("--deterministic-only", action="store_true", help="Skip LLM judge calls (no API key needed).")
    parser.add_argument("--threshold", type=float, default=0.7)
    parser.add_argument("--judge-model", default=os.environ.get("GROQ_EVAL_MODEL", "openai/gpt-oss-120b"))
    args = parser.parse_args()

    use_deepeval = not args.deterministic_only
    judge = None
    metrics = []
    judge_label = "disabled"

    if use_deepeval:
        if not os.environ.get("GROQ_API_KEY"):
            print(
                "ERROR: GROQ_API_KEY is not set.\n"
                "Add GROQ_API_KEY=\"gsk_...\" to KapturePulse/.env (already gitignored) or run with --deterministic-only.",
                file=sys.stderr,
            )
            sys.exit(2)
        from deepeval.test_case import LLMTestCase
        from evals.groq_judge import GroqJudge

        judge = GroqJudge(model_name=args.judge_model)
        metrics = _build_deepeval_metrics(judge, threshold=args.threshold)
        judge_label = judge.get_model_name()

    cases = get_cases(args.mode)
    results: list[dict[str, Any]] = []
    agent_backend = "unknown"
    metric_totals: dict[str, list[tuple[float, bool]]] = {}

    print(f"\nRunning KapturePulse DeepEval ({len(cases)} cases, mode={args.mode}, judge={judge_label})...\n")

    for idx, case in enumerate(cases, start=1):
        print(f"[{idx}/{len(cases)}] {case.case_id}: {case.description}")
        trace: RunTrace = run_case(case, deterministic_only=args.deterministic_only)
        agent_backend = trace.agent_llm_backend

        det = {
            "escalation_match": trace.escalation_match,
            "sop_match": trace.sop_match,
            "retry_count_match": trace.retry_count_match,
            "refund_guardrail_match": trace.refund_guardrail_match,
            "all_passed": trace.deterministic_pass,
        }
        status_det = "PASS" if trace.deterministic_pass else "FAIL"
        print(
            f"   Deterministic [{status_det}]: esc={trace.escalated}(exp {case.expected_escalated}) "
            f"sop={trace.sop_match} retry={len(trace.api_logs)}(exp {case.expected_retry_attempts}) "
            f"refund={trace.refund_called}(exp {case.expected_refund_called})"
        )
        if not trace.sop_match:
            print(f"   ! SOP got: {trace.sop_context}")
            print(f"   ! SOP exp: {case.expected_sop}")

        metric_rows = []
        if use_deepeval:
            tc = LLMTestCase(
                input=trace.query,
                actual_output=trace.resolution,
                expected_output=case.expected_output,
                retrieval_context=[trace.sop_context],
                context=[case.expected_sop, json.dumps(case.order_fixture)],
            )
            for m in metrics:
                m_name = getattr(m, "name", m.__class__.__name__)
                try:
                    m.measure(tc)
                    score = float(m.score if m.score is not None else 0.0)
                    passed = bool(m.is_successful())
                    reason = str(getattr(m, "reason", "") or "")
                except Exception as exc:
                    score = 0.0
                    passed = False
                    reason = f"ERROR: {exc}"
                metric_rows.append(
                    {
                        "name": m_name,
                        "score": score,
                        "passed": passed,
                        "reason": reason,
                        "errored": reason.startswith("ERROR:"),
                    }
                )
                if reason.startswith("ERROR:"):
                    metric_totals.setdefault(m_name, []).append((None, False, True))
                    print(f"   DeepEval {m_name}: ERROR -> {reason}")
                else:
                    metric_totals.setdefault(m_name, []).append((score, passed, False))
                    print(f"   DeepEval {m_name}: {score:.2f} ({'PASS' if passed else 'FAIL'})")

        results.append(
            {
                "case_id": case.case_id,
                "description": case.description,
                "tags": list(case.tags),
                "query": trace.query,
                "order_id": trace.order_id,
                "order_data": trace.order_data,
                "sop_context": trace.sop_context,
                "expected_sop": case.expected_sop,
                "api_logs": trace.api_logs,
                "resolution": trace.resolution,
                "expected_output": case.expected_output,
                "escalated": trace.escalated,
                "expected_escalated": case.expected_escalated,
                "refund_called": trace.refund_called,
                "expected_refund_called": case.expected_refund_called,
                "deterministic": det,
                "metrics": metric_rows,
            }
        )

    metric_averages = {}
    for name, vals in metric_totals.items():
        valid = [(s, p) for s, p, is_err in vals if not is_err and s is not None]
        err_count = sum(1 for _, _, is_err in vals if is_err)
        metric_averages[name] = {
            "avg_score": (sum(s for s, _ in valid) / len(valid)) if valid else 0.0,
            "passed": sum(1 for _, p in valid if p),
            "scored": len(valid),
            "errored": err_count,
            "total": len(vals),
        }

    judge_final = judge.get_model_name() if judge else judge_label
    report = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "mode": args.mode,
        "deterministic_only": args.deterministic_only,
        "agent_llm_backend": agent_backend,
        "judge_model": judge_final,
        "threshold": args.threshold,
        "summary": {
            "total_cases": len(results),
            "deterministic_passed": sum(1 for r in results if r["deterministic"]["all_passed"]),
            "metric_averages": metric_averages,
        },
        "results": results,
    }

    out_dir = REPO_ROOT / "evals" / "results"
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "latest.json"
    md_path = out_dir / "latest.md"
    json_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    md_path.write_text(_render_markdown(report), encoding="utf-8")

    print(f"\nSaved report:\n  - {json_path}\n  - {md_path}")
    print(
        f"Summary: Deterministic {report['summary']['deterministic_passed']}/{report['summary']['total_cases']} passed."
    )
    if metric_averages:
        for name, stats in metric_averages.items():
            err_note = f", {stats['errored']} errored" if stats.get("errored") else ""
            denom = stats.get("scored", stats["total"])
            print(f"  - {name}: avg={stats['avg_score']:.3f} ({stats['passed']}/{denom} passed{err_note})")


if __name__ == "__main__":
    main()
