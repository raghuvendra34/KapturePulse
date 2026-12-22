"""Pytest / DeepEval integration tests for KapturePulse AI.

Run with:
    deepeval test run evals/test_kapturepulse_deepeval.py
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import pytest
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

load_dotenv(REPO_ROOT / ".env", override=False)

from evals.dataset import EvalCase, get_cases
from evals.harness import run_case


@pytest.mark.parametrize("case", get_cases("core"), ids=lambda c: c.case_id)
def test_kapturepulse_core_guardrails(case: EvalCase):
    trace = run_case(case, deterministic_only=not (os.environ.get("GOOGLE_API_KEY") or os.environ.get("GROQ_API_KEY")))
    assert trace.escalation_match, f"{case.case_id}: escalated={trace.escalated}, expected={case.expected_escalated}"
    assert trace.sop_match, f"{case.case_id}: sop={trace.sop_context!r}, expected={case.expected_sop!r}"
    assert trace.retry_count_match, f"{case.case_id}: attempts={len(trace.api_logs)}, expected={case.expected_retry_attempts}"
    assert trace.refund_guardrail_match, f"{case.case_id}: refund_called={trace.refund_called}, expected={case.expected_refund_called}"


@pytest.mark.skipif(not os.environ.get("GROQ_API_KEY"), reason="GROQ_API_KEY not set in environment or .env")
@pytest.mark.parametrize("case", get_cases("core"), ids=lambda c: c.case_id)
def test_kapturepulse_deepeval_metrics(case: EvalCase):
    from deepeval import assert_test
    from deepeval.metrics import AnswerRelevancyMetric, FaithfulnessMetric, GEval
    from deepeval.test_case import LLMTestCase, SingleTurnParams
    from evals.groq_judge import GroqJudge

    judge = GroqJudge()
    trace = run_case(case, deterministic_only=False)

    tc = LLMTestCase(
        input=trace.query,
        actual_output=trace.resolution,
        expected_output=case.expected_output,
        retrieval_context=[trace.sop_context],
        context=[case.expected_sop, json.dumps(case.order_fixture)],
    )
    metrics = [
        FaithfulnessMetric(threshold=0.7, model=judge, include_reason=True, async_mode=False),
        AnswerRelevancyMetric(threshold=0.7, model=judge, include_reason=True, async_mode=False),
        GEval(
            name="Policy & Guardrail Compliance",
            criteria=(
                "Verify the reply follows the retrieved SOP, enforces the INR 2000 auto-refund guardrail, "
                "escalates BFSI high-value disputes to L2 with an RCA note, and responds empathetically."
            ),
            evaluation_params=[
                SingleTurnParams.INPUT,
                SingleTurnParams.ACTUAL_OUTPUT,
                SingleTurnParams.EXPECTED_OUTPUT,
                SingleTurnParams.RETRIEVAL_CONTEXT,
            ],
            threshold=0.7,
            model=judge,
            async_mode=False,
        ),
    ]
    assert_test(tc, metrics)
