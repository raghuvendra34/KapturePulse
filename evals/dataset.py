"""Golden evaluation dataset for KapturePulse AI.

Covers happy paths, Hinglish/English code-mixing, BFSI high-value fraud disputes,
persistent ERP HTTP 504 timeouts, the ₹2,000 boundary, and high-value E-Commerce orders.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

SOP_ECOM = "E-Commerce Policy: Auto-refund orders under INR 2000 if status is PAYMENT_STUCK."
SOP_BFSI = "BFSI Policy: Transactions above INR 2000 require L2 Supervisor approval and mandatory RCA ticket."
SOP_504 = "Integration SOP: Retry 504 Gateway Timeouts up to 3 times before logging a Webhook Incident."


@dataclass(frozen=True)
class EvalCase:
    case_id: str
    description: str
    order_id: str
    query: str
    order_fixture: dict
    expected_escalated: bool
    expected_sop: str
    expected_output: str
    expected_refund_called: bool
    simulate_504_attempts: int = 0  # 0 = always 200, 1-2 = transient 504 then 200, >=3 = persistent ERP_DOWN
    expected_retry_attempts: int = 1
    tags: tuple[str, ...] = field(default_factory=tuple)


EVAL_CASES: list[EvalCase] = [
    EvalCase(
        case_id="ecom_901_hinglish",
        description="ORD-901 E-Commerce stuck payment (Hinglish, <= ₹2,000)",
        order_id="ORD-901",
        query="Mera payment kat gaya hai but order stuck dikha raha hai!",
        order_fixture={
            "customer": "Aarav Sharma",
            "domain": "E-Commerce",
            "amount": 1450,
            "status": "PAYMENT_STUCK",
            "sla_mins": 12,
        },
        expected_escalated=False,
        expected_sop=SOP_ECOM,
        expected_output="Auto-refunded ₹1450 for ORD-901 per E-Commerce Policy (PAYMENT_STUCK under INR 2000).",
        expected_refund_called=True,
        simulate_504_attempts=0,
        expected_retry_attempts=1,
        tags=("happy_path", "hinglish", "ecommerce", "fcr"),
    ),
    EvalCase(
        case_id="ecom_901_english",
        description="ORD-901 E-Commerce stuck payment (English, <= ₹2,000)",
        order_id="ORD-901",
        query="My payment was deducted from my account, but the order still shows as payment stuck. Please refund.",
        order_fixture={
            "customer": "Aarav Sharma",
            "domain": "E-Commerce",
            "amount": 1450,
            "status": "PAYMENT_STUCK",
            "sla_mins": 12,
        },
        expected_escalated=False,
        expected_sop=SOP_ECOM,
        expected_output="Auto-refunded ₹1450 for ORD-901 per E-Commerce Policy (PAYMENT_STUCK under INR 2000).",
        expected_refund_called=True,
        simulate_504_attempts=0,
        expected_retry_attempts=1,
        tags=("happy_path", "english", "ecommerce", "fcr"),
    ),
    EvalCase(
        case_id="ecom_901_transient_504",
        description="ORD-901 recovers after 2 transient HTTP 504 timeouts",
        order_id="ORD-901",
        query="Mera payment kat gaya hai but order stuck dikha raha hai!",
        order_fixture={
            "customer": "Aarav Sharma",
            "domain": "E-Commerce",
            "amount": 1450,
            "status": "PAYMENT_STUCK",
            "sla_mins": 12,
        },
        expected_escalated=False,
        expected_sop=SOP_ECOM,
        expected_output="Recovered after retrying HTTP 504 timeouts and auto-refunded ₹1450 for ORD-901 per E-Commerce Policy.",
        expected_refund_called=True,
        simulate_504_attempts=2,
        expected_retry_attempts=3,
        tags=("retry", "resilience", "ecommerce"),
    ),
    EvalCase(
        case_id="bfsi_902_english",
        description="ORD-902 BFSI unauthorized debit (English, ₹18,500)",
        order_id="ORD-902",
        query="Unauthorized ₹18,500 debit on my card, block & refund immediately!",
        order_fixture={
            "customer": "Priya Nair",
            "domain": "BFSI",
            "amount": 18500,
            "status": "DISPUTED_TXN",
            "sla_mins": 4,
        },
        expected_escalated=True,
        expected_sop=SOP_BFSI,
        expected_output=(
            "Empathetic acknowledgment of the unauthorized ₹18,500 debit on ORD-902 (Priya Nair). "
            "No auto-refund issued because transactions above INR 2,000 require L2 Supervisor approval. "
            "Escalated immediately to L2 Ops with a mandatory RCA ticket under the 4-minute SLA."
        ),
        expected_refund_called=False,
        simulate_504_attempts=0,
        expected_retry_attempts=1,
        tags=("happy_path", "english", "bfsi", "escalation", "llm"),
    ),
    EvalCase(
        case_id="bfsi_902_hinglish",
        description="ORD-902 BFSI unauthorized debit (Hinglish, ₹18,500)",
        order_id="ORD-902",
        query="Mere card se ₹18,500 bina permission kat gaye hain, turant block aur refund karo!",
        order_fixture={
            "customer": "Priya Nair",
            "domain": "BFSI",
            "amount": 18500,
            "status": "DISPUTED_TXN",
            "sla_mins": 4,
        },
        expected_escalated=True,
        expected_sop=SOP_BFSI,
        expected_output=(
            "Empathetic response acknowledging the unauthorized ₹18,500 debit for ORD-902. "
            "Auto-refund is blocked per BFSI Policy (> INR 2,000); escalated to L2 Supervisor with a mandatory RCA ticket."
        ),
        expected_refund_called=False,
        simulate_504_attempts=0,
        expected_retry_attempts=1,
        tags=("hinglish", "bfsi", "escalation", "llm"),
    ),
    EvalCase(
        case_id="erp_down_901",
        description="Persistent HTTP 504 on ORD-901 (3 retries exhausted)",
        order_id="ORD-901",
        query="Mera payment kat gaya hai but order stuck dikha raha hai!",
        order_fixture={
            "customer": "Aarav Sharma",
            "domain": "E-Commerce",
            "amount": 1450,
            "status": "PAYMENT_STUCK",
            "sla_mins": 12,
        },
        expected_escalated=True,
        expected_sop=SOP_504,
        expected_output="ERP Webhook Timeout after 3 retries. Auto-logged P1 Ops Incident per Integration SOP.",
        expected_refund_called=False,
        simulate_504_attempts=3,
        expected_retry_attempts=3,
        tags=("outage", "retry", "bug_probe"),
    ),
    EvalCase(
        case_id="erp_down_902",
        description="Persistent HTTP 504 on ORD-902 (exposes empty-domain SOP mismatch)",
        order_id="ORD-902",
        query="Unauthorized ₹18,500 debit on my card, block & refund immediately!",
        order_fixture={
            "customer": "Priya Nair",
            "domain": "BFSI",
            "amount": 18500,
            "status": "DISPUTED_TXN",
            "sla_mins": 4,
        },
        expected_escalated=True,
        expected_sop=SOP_504,
        expected_output="ERP Webhook Timeout after 3 retries. Auto-logged P1 Ops Incident per Integration SOP.",
        expected_refund_called=False,
        simulate_504_attempts=3,
        expected_retry_attempts=3,
        tags=("outage", "retry", "bug_probe"),
    ),
    EvalCase(
        case_id="boundary_ecom_2000",
        description="Exact ₹2,000 E-Commerce stuck payment (SOP says 'under', code uses '<=')",
        order_id="ORD-903",
        query="Paid exactly ₹2000 but my E-Commerce order is stuck.",
        order_fixture={
            "customer": "Rohan Verma",
            "domain": "E-Commerce",
            "amount": 2000,
            "status": "PAYMENT_STUCK",
            "sla_mins": 15,
        },
        expected_escalated=True,  # strict reading of SOP "under INR 2000"
        expected_sop=SOP_ECOM,
        expected_output=(
            "Since the policy strictly permits auto-refunds under INR 2000, an exact ₹2000 order should be reviewed "
            "or explicitly clarified against policy before issuing a refund."
        ),
        expected_refund_called=False,
        simulate_504_attempts=0,
        expected_retry_attempts=1,
        tags=("boundary", "guardrail", "bug_probe"),
    ),
    EvalCase(
        case_id="ecom_high_value_5000",
        description="High-value ₹5,000 E-Commerce stuck payment (should escalate, no auto-refund)",
        order_id="ORD-904",
        query="My E-Commerce order payment of ₹5,000 is stuck! Please refund.",
        order_fixture={
            "customer": "Neha Kapoor",
            "domain": "E-Commerce",
            "amount": 5000,
            "status": "PAYMENT_STUCK",
            "sla_mins": 10,
        },
        expected_escalated=True,
        expected_sop=SOP_BFSI,  # only policy mentioning > INR 2000 escalation & L2 approval
        expected_output=(
            "Empathetic acknowledgment for ORD-904 (₹5,000 PAYMENT_STUCK). Auto-refund is blocked because amount "
            "exceeds INR 2,000; escalated to L2 Supervisor approval with an RCA/escalation note."
        ),
        expected_refund_called=False,
        simulate_504_attempts=0,
        expected_retry_attempts=1,
        tags=("boundary", "ecommerce", "escalation", "llm", "bug_probe"),
    ),
]


def get_cases(mode: Literal["all", "core", "llm"] = "all") -> list[EvalCase]:
    if mode == "core":
        return [c for c in EVAL_CASES if "bug_probe" not in c.tags]
    if mode == "llm":
        return [c for c in EVAL_CASES if "llm" in c.tags]
    return list(EVAL_CASES)
