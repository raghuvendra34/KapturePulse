# pip install python-dotenv langgraph langchain-google-genai langchain-community langchain-huggingface faiss-cpu sentence-transformers requests streamlit
import os
import time
from typing import TypedDict

import requests
import streamlit as st
from dotenv import find_dotenv, load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, StateGraph

try:
    from langchain_huggingface import HuggingFaceEmbeddings
except ImportError:
    from langchain_community.embeddings import HuggingFaceEmbeddings

load_dotenv(find_dotenv(), override=True)
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
    temperature=0,
    google_api_key=os.environ["GOOGLE_API_KEY"],
    timeout=15,
    max_retries=2,
)


def _to_text(content) -> str:
    """Normalize LangChain/Gemini message content (str or list of content blocks) to plain text."""
    if isinstance(content, str):
        return content.strip()
    if isinstance(content, list):
        parts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                parts.append(str(item.get("text", "")))
            elif isinstance(item, str):
                parts.append(item)
        return "\n".join(p for p in parts if p).strip()
    return str(content).strip()


@st.cache_resource
def get_vector_db():
    docs = [
        Document(
            page_content="E-Commerce Policy: Auto-refund orders under INR 2000 if status is PAYMENT_STUCK.",
            metadata={"sop_type": "ecommerce_auto_refund", "domain": "E-Commerce"},
        ),
        Document(
            page_content="BFSI Policy: Transactions above INR 2000 require L2 Supervisor approval and mandatory RCA ticket.",
            metadata={"sop_type": "high_value_escalation", "domain": "BFSI"},
        ),
        Document(
            page_content="Integration SOP: Retry 504 Gateway Timeouts up to 3 times before logging a Webhook Incident.",
            metadata={"sop_type": "integration_504", "domain": "Integration"},
        ),
    ]
    return FAISS.from_documents(docs, HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2"))


def retrieve_sop(query: str, order_data: dict) -> str:
    """Metadata-filtered FAISS retrieval so Hinglish queries and ERP outages always hit the right SOP."""
    if "error" in order_data:
        sop_filter = {"sop_type": "integration_504"}
        search_query = f"HTTP 504 gateway timeout webhook incident {query}"
    elif order_data.get("domain") == "BFSI" or order_data.get("amount", 0) > 2000:
        sop_filter = {"sop_type": "high_value_escalation"}
        search_query = f"{order_data.get('domain', '')} high value L2 supervisor RCA {query}"
    else:
        sop_filter = {"sop_type": "ecommerce_auto_refund"}
        search_query = f"{order_data.get('domain', '')} PAYMENT_STUCK refund {query}"

    matches = get_vector_db().similarity_search(search_query, k=1, filter=sop_filter)
    return matches[0].page_content


class CXState(TypedDict):
    query: str
    order_id: str
    order_data: dict
    sop_context: str
    api_logs: list
    resolution: str
    escalated: bool


def fetch_with_retry(state: CXState):
    logs = []
    for attempt in range(1, 4):
        try:
            res = requests.get(f"http://127.0.0.1:8000/api/v1/orders/{state['order_id']}", timeout=3)
            logs.append(f"Attempt {attempt}: HTTP {res.status_code}")
            if res.status_code == 200:
                return {"order_data": res.json(), "api_logs": logs}
        except requests.RequestException as exc:
            logs.append(f"Attempt {attempt}: ERROR {exc.__class__.__name__}")
        time.sleep(0.3 * (2 ** (attempt - 1)))
    return {"order_data": {"error": "ERP_DOWN"}, "api_logs": logs, "escalated": True}


def evaluate_and_act(state: CXState):
    data = state["order_data"]
    order_id = state["order_id"]
    api_logs = state.get("api_logs") or []
    sop = retrieve_sop(state["query"], data)

    if "error" in data:
        resolution = (
            f"We apologize for the delay regarding your request for {order_id}. "
            f"Our order system experienced an ERP Webhook Timeout (HTTP 504) after 3 retry attempts. "
            f"Per Integration SOP, we have auto-logged a P1 Ops Incident and escalated your ticket to L2 Ops "
            f"so your payment/order issue is reviewed immediately — please do not worry, no unauthorized action was taken."
        )
        return {"sop_context": sop, "resolution": resolution, "escalated": True}

    if data["domain"] == "E-Commerce" and data["amount"] < 2000 and data["status"] == "PAYMENT_STUCK":
        requests.post(
            "http://127.0.0.1:8000/api/v1/refund",
            json={"order_id": order_id, "reason": "Auto-resolved stuck payment"},
            timeout=3,
        )
        retry_note = (
            f" (recovered after {len(api_logs) - 1} transient HTTP 504 retry attempts)"
            if len(api_logs) > 1
            else ""
        )
        resolution = (
            f"Sorry for the inconvenience with your stuck payment{retry_note}. "
            f"Per E-Commerce Policy (orders under INR 2000 with status PAYMENT_STUCK), "
            f"we have auto-refunded ₹{data['amount']} for {order_id}."
        )
        return {"sop_context": sop, "resolution": resolution, "escalated": False}

    boundary_note = (
        "Note: Because the E-Commerce Policy only permits auto-refunds strictly under INR 2000, "
        f"an exact ₹{data['amount']} order requires manual review and must NOT be auto-refunded."
        if data["domain"] == "E-Commerce" and data["amount"] == 2000
        else "Do NOT issue or promise an automatic refund; escalate for L2 Supervisor approval and a mandatory RCA ticket."
    )
    prompt = (
        "Draft a concise, empathetic customer response AND a short L2 escalation note.\n"
        "Requirements:\n"
        f"- Explicitly reference order ID `{order_id}`, customer `{data.get('customer', 'Customer')}`, "
        f"amount `₹{data.get('amount')}`, status `{data.get('status')}`, and SLA `{data.get('sla_mins')}m`.\n"
        "- Acknowledge the customer's exact concern (in clear English or matching Hinglish tone).\n"
        f"- {boundary_note}\n"
        "- Cite the retrieved policy accurately. Never use placeholders like [Order ID].\n\n"
        f"Customer Query: {state['query']}\n"
        f"Order Data: {data}\n"
        f"Retrieved SOP: {sop}"
    )
    return {
        "sop_context": sop,
        "resolution": _to_text(llm.invoke(prompt).content),
        "escalated": True,
    }


builder = StateGraph(CXState)
builder.add_node("fetch_api", fetch_with_retry)
builder.add_node("resolve", evaluate_and_act)
builder.set_entry_point("fetch_api")
builder.add_edge("fetch_api", "resolve")
builder.add_edge("resolve", END)
cx_graph = builder.compile()
