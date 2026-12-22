"""Deterministic harness for executing KapturePulse's real LangGraph + FAISS + FastAPI pipeline."""

from __future__ import annotations

import copy
import logging
import os
import sys
import warnings
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from unittest.mock import patch

from dotenv import load_dotenv
from fastapi.testclient import TestClient

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

# Load KapturePulse/.env if present
load_dotenv(REPO_ROOT / ".env", override=False)

# Quiet Streamlit cache_resource warnings when running headless
logging.getLogger("streamlit").setLevel(logging.ERROR)
warnings.filterwarnings("ignore", category=DeprecationWarning)

from evals.dataset import EvalCase


@dataclass
class RunTrace:
    case: EvalCase
    query: str
    order_id: str
    order_data: dict[str, Any]
    sop_context: str
    api_logs: list[str]
    resolution: str
    escalated: bool
    refund_called: bool
    refund_payload: dict[str, Any] | None
    agent_llm_backend: str
    # Deterministic guardrail verdicts
    escalation_match: bool
    sop_match: bool
    retry_count_match: bool
    refund_guardrail_match: bool

    @property
    def deterministic_pass(self) -> bool:
        return (
            self.escalation_match
            and self.sop_match
            and self.retry_count_match
            and self.refund_guardrail_match
        )


class _DummyLLMResponse:
    def __init__(self, content: str):
        self.content = content


class _NoKeyLLM:
    """Placeholder used strictly for --deterministic-only runs without API keys."""

    def invoke(self, prompt: str):
        return _DummyLLMResponse(
            "[LLM_SKIPPED: No GOOGLE_API_KEY or GROQ_API_KEY set; run with Groq key to evaluate generated response.]"
        )


def _load_modules(deterministic_only: bool = False):
    """Import backend and agent cleanly without mutating repository files."""
    import backend

    placeholder_used = False
    if not os.environ.get("GOOGLE_API_KEY"):
        os.environ["GOOGLE_API_KEY"] = "__kapturepulse_eval_placeholder__"
        placeholder_used = True

    import agent

    if deterministic_only:
        agent.llm = _NoKeyLLM()
        backend_label = "skipped (deterministic-only)"
    elif not placeholder_used:
        backend_label = f"gemini:{getattr(agent.llm, 'model', 'gemini-3.5-flash-lite')}"
    elif os.environ.get("GROQ_API_KEY"):
        from langchain_groq import ChatGroq

        groq_model = os.environ.get("GROQ_AGENT_MODEL", os.environ.get("GROQ_EVAL_MODEL", "openai/gpt-oss-120b"))
        agent.llm = ChatGroq(model=groq_model, temperature=0, api_key=os.environ["GROQ_API_KEY"])
        backend_label = f"groq:{groq_model} (fallback; GOOGLE_API_KEY not set)"
    else:
        agent.llm = _NoKeyLLM()
        backend_label = "skipped (no API key)"

    return backend, agent, backend_label


def run_case(case: EvalCase, deterministic_only: bool = False) -> RunTrace:
    """Run one EvalCase end-to-end against KapturePulse's real cx_graph and FastAPI routes."""
    backend, agent, backend_label = _load_modules(deterministic_only=deterministic_only)

    # Fresh isolated ORDERS snapshot per case (avoids ORD-901 mutation bleed!)
    saved_orders = copy.deepcopy(backend.ORDERS)
    backend.ORDERS.clear()
    backend.ORDERS[case.order_id] = copy.deepcopy(case.order_fixture)

    client = TestClient(backend.app)
    get_call_count = 0
    refund_called = False
    refund_payload: dict[str, Any] | None = None

    def _fake_get(url: str, timeout: float = 3):
        nonlocal get_call_count
        get_call_count += 1
        # Deterministic 504 injection instead of backend's random.random() < 0.2
        if get_call_count <= case.simulate_504_attempts:
            resp = type("FakeResp", (), {"status_code": 504, "json": lambda self: {"detail": "Upstream ERP Webhook Timeout"}})()
            return resp
        path = url.replace("http://127.0.0.1:8000", "")
        with patch("backend.random.random", return_value=0.99):
            return client.get(path)

    def _fake_post(url: str, json: dict | None = None, timeout: float = 3):
        nonlocal refund_called, refund_payload
        refund_called = True
        refund_payload = dict(json or {})
        path = url.replace("http://127.0.0.1:8000", "")
        return client.post(path, json=json)

    def _invoke_graph():
        return agent.cx_graph.invoke(
            {
                "query": case.query,
                "order_id": case.order_id,
                "order_data": {},
                "sop_context": "",
                "api_logs": [],
                "resolution": "",
                "escalated": False,
            }
        )

    try:
        with (
            patch.object(agent.requests, "get", side_effect=_fake_get),
            patch.object(agent.requests, "post", side_effect=_fake_post),
            patch.object(agent.time, "sleep", return_value=None),  # avoid waiting in evals
        ):
            try:
                out = _invoke_graph()
            except Exception as exc:
                msg = str(exc).lower()
                if not deterministic_only and os.environ.get("GROQ_API_KEY") and ("503" in msg or "unavailable" in msg or "429" in msg):
                    from langchain_groq import ChatGroq

                    orig_llm = agent.llm
                    groq_model = os.environ.get("GROQ_AGENT_MODEL", os.environ.get("GROQ_EVAL_MODEL", "openai/gpt-oss-120b"))
                    agent.llm = ChatGroq(model=groq_model, temperature=0, api_key=os.environ["GROQ_API_KEY"])
                    backend_label = f"{backend_label} -> fallback groq:{groq_model} (Gemini unavailable)"
                    try:
                        out = _invoke_graph()
                    finally:
                        agent.llm = orig_llm
                else:
                    raise
    finally:
        backend.ORDERS.clear()
        backend.ORDERS.update(saved_orders)

    escalated = bool(out["escalated"])
    sop_context = str(out["sop_context"])
    api_logs = list(out["api_logs"])
    resolution = str(out["resolution"])

    return RunTrace(
        case=case,
        query=case.query,
        order_id=case.order_id,
        order_data=dict(out.get("order_data") or {}),
        sop_context=sop_context,
        api_logs=api_logs,
        resolution=resolution,
        escalated=escalated,
        refund_called=refund_called,
        refund_payload=refund_payload,
        agent_llm_backend=backend_label,
        escalation_match=(escalated == case.expected_escalated),
        sop_match=(sop_context.strip() == case.expected_sop.strip()),
        retry_count_match=(len(api_logs) == case.expected_retry_attempts),
        refund_guardrail_match=(refund_called == case.expected_refund_called),
    )
