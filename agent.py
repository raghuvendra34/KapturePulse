# pip install python-dotenv langgraph langchain-google-genai langchain-community faiss-cpu sentence-transformers requests streamlit
import os, time, requests, streamlit as st
from dotenv import load_dotenv, find_dotenv
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings

load_dotenv(find_dotenv(), override=True)
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0, google_api_key=os.environ["GOOGLE_API_KEY"], transport="rest", timeout=15, max_retries=1)

@st.cache_resource
def get_vector_db():
    sops = [
        "E-Commerce Policy: Auto-refund orders under INR 2000 if status is PAYMENT_STUCK.",
        "BFSI Policy: Transactions above INR 2000 require L2 Supervisor approval and mandatory RCA ticket.",
        "Integration SOP: Retry 504 Gateway Timeouts up to 3 times before logging a Webhook Incident."
    ]
    return FAISS.from_texts(sops, HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2"))

class CXState(TypedDict):
    query: str; order_id: str; order_data: dict; sop_context: str; api_logs: list; resolution: str; escalated: bool

def fetch_with_retry(state: CXState):
    logs = []
    for attempt in range(1, 4):
        res = requests.get(f"http://127.0.0.1:8000/api/v1/orders/{state['order_id']}", timeout=3)
        logs.append(f"Attempt {attempt}: HTTP {res.status_code}")
        if res.status_code == 200:
            return {"order_data": res.json(), "api_logs": logs}
        time.sleep(0.3 * attempt)
    return {"order_data": {"error": "ERP_DOWN"}, "api_logs": logs, "escalated": True}

def evaluate_and_act(state: CXState):
    data = state["order_data"]
    sop = get_vector_db().similarity_search(f"{data.get('domain', '')} {state['query']}", k=1)[0].page_content
    if "error" in data:
        return {"sop_context": sop, "resolution": "ERP Webhook Timeout after 3 retries. Auto-logged P1 Ops Incident.", "escalated": True}
    if data["amount"] <= 2000 and data["status"] == "PAYMENT_STUCK":
        requests.post("http://127.0.0.1:8000/api/v1/refund", json={"order_id": state["order_id"], "reason": "Auto-resolved stuck payment"}, timeout=3)
        return {"sop_context": sop, "resolution": f"Auto-refunded ₹{data['amount']} for {state['order_id']} per SOP.", "escalated": False}
    prompt = f"Draft a concise, empathetic CX response & L2 escalation note.\nQuery: {state['query']}\nOrder: {data}\nSOP: {sop}"
    return {"sop_context": sop, "resolution": llm.invoke(prompt).content, "escalated": True}

builder = StateGraph(CXState)
builder.add_node("fetch_api", fetch_with_retry); builder.add_node("resolve", evaluate_and_act)
builder.set_entry_point("fetch_api"); builder.add_edge("fetch_api", "resolve"); builder.add_edge("resolve", END)
cx_graph = builder.compile()
