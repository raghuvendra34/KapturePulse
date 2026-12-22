import datetime
import html

import streamlit as st
import threading, time, uvicorn
from backend import app as fastapi_app

@st.cache_resource
def boot_backend():
    threading.Thread(target=uvicorn.run, args=(fastapi_app,), kwargs={"host": "127.0.0.1", "port": 8000}, daemon=True).start()
    time.sleep(0.5)

boot_backend()

from agent import cx_graph

st.set_page_config(page_title="KapturePulse AI", layout="wide")

CASES = {
    "ORD-901": {
        "label": "ORD-901, ₹1,450, auto-refund case",
        "msg": "Mera payment kat gaya hai but order stuck dikha raha hai!",
    },
    "ORD-902": {
        "label": "ORD-902, ₹18,500, bank escalation case",
        "msg": "Unauthorized ₹18,500 debit on my card, block & refund immediately!",
    },
}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Young+Serif&family=Hanken+Grotesk:wght@400;500;600;700&family=Spline+Sans+Mono:wght@400;500&display=swap');

:root {
  --ground: #DCE6E0;
  --sheet: #F5F8F3;
  --ink: #1C2B4A;
  --saffron: #E3A02B;
  --bottle: #1F6B52;
  --madder: #A93226;
}

.stApp { background: var(--ground); color: var(--ink); font-family: 'Hanken Grotesk', sans-serif; }
.stApp::before {
  content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0;
  background:
    repeating-radial-gradient(circle at 0% 0%, transparent 0 14px, rgba(28,43,74,.06) 14px 15px),
    repeating-radial-gradient(circle at 100% 100%, transparent 0 14px, rgba(31,107,82,.08) 14px 15px);
  -webkit-mask-image: linear-gradient(135deg, #000 0%, transparent 36%, transparent 64%, #000 100%);
  mask-image: linear-gradient(135deg, #000 0%, transparent 36%, transparent 64%, #000 100%);
}
header[data-testid="stHeader"] { background: transparent; }
footer { visibility: hidden; }
.block-container { max-width: 1160px; padding: 2.4rem 2rem 4rem; position: relative; z-index: 1; }

/* Masthead */
.mast { display: flex; align-items: baseline; justify-content: space-between; gap: 1rem 2rem; flex-wrap: wrap; margin-bottom: 1.8rem; }
.mast h1 { font-family: 'Young Serif', serif; font-weight: 400; font-size: clamp(2.2rem, 5vw, 3.4rem); line-height: 1; margin: 0; padding: 0; letter-spacing: -.01em; color: var(--ink); }
.mast p { margin: 0; max-width: 34ch; font-size: .95rem; line-height: 1.45; color: var(--ink); opacity: .8; }

/* Left column: the counterfoil */
div[data-testid="stColumn"]:first-child, div[data-testid="column"]:first-child {
  background: var(--sheet); border: 1px solid var(--ink); padding: 1.4rem 1.5rem 1.7rem !important; position: relative;
}
div[data-testid="stColumn"]:first-child::after, div[data-testid="column"]:first-child::after {
  content: ""; position: absolute; top: 0; bottom: 0; right: -7px; width: 14px;
  background: radial-gradient(circle, var(--ground) 5px, transparent 5.5px) 0 0 / 14px 20px repeat-y;
}

.sec { font-family: 'Young Serif', serif; font-weight: 400; font-size: 1.35rem; margin: 1.8rem 0 .6rem; color: var(--ink); }
.sec.first { margin-top: 0; }

/* Inputs */
.stSelectbox label p, .stTextArea label p { font-weight: 600; font-size: .92rem; color: var(--ink); }
div[data-baseweb="select"] > div, .stTextArea textarea {
  background: #fff !important; border: 1px solid var(--ink) !important; border-radius: 3px !important; color: var(--ink) !important;
}
.stTextArea textarea { font-size: 1rem; line-height: 1.5; }
.stTextArea textarea:focus { box-shadow: 0 0 0 3px rgba(227,160,43,.6) !important; }
.stButton > button {
  background: var(--ink) !important; color: var(--sheet) !important; border: 0 !important; border-radius: 3px !important;
  font-weight: 600; padding: .65rem 1.4rem; transition: background .15s, transform .1s;
}
.stButton > button p { color: inherit !important; }
.stButton > button:hover { background: var(--bottle) !important; }
.stButton > button:active { transform: translateY(1px); }
.stButton > button:focus-visible { outline: 3px solid var(--saffron); outline-offset: 2px; }

/* Verdict stamp */
.stamp-row { display: flex; align-items: center; gap: 1.6rem; flex-wrap: wrap; margin: .4rem 0 1.2rem; }
.stamp {
  display: inline-block; padding: .55rem 1.2rem; text-align: center; line-height: 1.1;
  border: 3px solid currentColor; outline: 1px solid currentColor; outline-offset: 3px; border-radius: 4px;
  font-family: 'Young Serif', serif; transform: rotate(-3deg); mix-blend-mode: multiply;
  animation: land .45s cubic-bezier(.2,.9,.3,1.2) both;
}
.stamp small { display: block; font-family: 'Hanken Grotesk', sans-serif; font-weight: 700; font-size: .66rem; letter-spacing: .12em; }
.stamp b { display: block; font-weight: 400; font-size: 1.9rem; letter-spacing: .04em; margin: .15rem 0; }
.stamp.ok { color: var(--bottle); }
.stamp.hot { color: var(--madder); }
@keyframes land { from { opacity: 0; transform: rotate(-9deg) scale(1.5); } to { opacity: .94; transform: rotate(-3deg) scale(1); } }
.sla { font-size: .95rem; line-height: 1.4; max-width: 30ch; }
.sla strong { display: block; font-size: 1.05rem; }

/* Policy note, rail, reply */
.policy { border-left: 5px solid var(--saffron); background: rgba(245,248,243,.75); padding: .8rem 1rem; max-width: 64ch; line-height: 1.55; }
.rail { list-style: none; margin: .4rem 0 0 .5rem; padding: 0 0 0 1.4rem; border-left: 2px solid var(--ink); }
.rail li { position: relative; padding: .35rem 0 .35rem .2rem; font-family: 'Spline Sans Mono', monospace; font-size: .84rem; line-height: 1.5; word-break: break-word; }
.rail li::before { content: ""; position: absolute; left: calc(-1.4rem - 7px); top: .75rem; width: 12px; height: 12px; border-radius: 50%; background: var(--sheet); border: 2px solid var(--ink); }
.rail li:last-child::before { background: var(--ink); }
.reply { background: var(--sheet); border: 1px solid var(--ink); box-shadow: 6px 6px 0 rgba(28,43,74,.14); padding: 1.1rem 1.3rem; max-width: 62ch; line-height: 1.65; font-size: 1.02rem; }
.empty { max-width: 46ch; line-height: 1.6; padding: 1.6rem 0; }
.empty b { display: block; font-family: 'Young Serif', serif; font-weight: 400; font-size: 1.5rem; margin-bottom: .4rem; }

@media (prefers-reduced-motion: reduce) {
  .stamp { animation: none; }
  .stButton > button { transition: none; }
}
"""

st.markdown("<style>" + CSS + "</style>", unsafe_allow_html=True)
st.markdown(
    '<div class="mast"><h1>KapturePulse</h1>'
    "<p>Test console for the support agent. Pick a case, run it, and check what the agent did.</p></div>",
    unsafe_allow_html=True,
)

col1, col2 = st.columns([1, 1.85], gap="large")

with col1:
    st.markdown('<h2 class="sec first">Customer case</h2>', unsafe_allow_html=True)
    oid = st.selectbox("Choose a case", list(CASES), format_func=lambda k: CASES[k]["label"])
    query = st.text_area(
        "What the customer wrote (Hinglish or English)",
        CASES[oid]["msg"],
        key=f"msg_{oid}",
        height=150,
    )
    run_btn = st.button("Resolve ticket", type="primary")

with col2:
    if not run_btn:
        st.markdown(
            '<div class="empty"><b>No ticket run yet.</b>'
            "Choose a case on the left and press Resolve ticket. "
            "The agent's decision, the policy it used and its reply will appear here.</div>",
            unsafe_allow_html=True,
        )
    else:
        try:
            with st.spinner("The agent is working on it."):
                out = cx_graph.invoke({
                    "query": query, "order_id": oid, "order_data": {}, "sop_context": "",
                    "api_logs": [], "resolution": "", "escalated": False,
                })
        except Exception as exc:  # show the cause instead of a blank panel
            st.error(f"The agent stopped with an error: {exc}")
            st.stop()

        esc = html.escape
        escalated = bool(out["escalated"])
        stamp_cls, verdict = ("hot", "Escalated") if escalated else ("ok", "Resolved")
        sla_mins = (out.get("order_data") or {}).get("sla_mins")
        sla_note = (
            f"SLA is critical, {sla_mins} minutes left."
            if sla_mins is not None
            else "P1 Ops Incident logged — SLA monitoring active."
        )
        sla_head, sla_note = (
            ("Sent to L2 Ops", sla_note)
            if escalated
            else ("Closed on first contact", "SLA is safe.")
        )
        today = datetime.date.today().strftime("%d %b %Y").upper()

        steps = "".join(f"<li>{esc(line)}</li>" for line in out["api_logs"])
        reply = esc(out["resolution"]).replace("\n", "<br>")

        st.markdown(
            f'<div class="stamp-row"><div class="stamp {stamp_cls}"><small>KAPTUREPULSE</small>'
            f"<b>{verdict}</b><small>{today}</small></div>"
            f'<div class="sla"><strong>{sla_head}</strong>{sla_note}</div></div>'
            f'<h2 class="sec">Policy the agent followed</h2>'
            f'<div class="policy">{esc(out["sop_context"])}</div>'
            f'<h2 class="sec">What the agent did</h2><ul class="rail">{steps}</ul>'
            f'<h2 class="sec">Reply to the customer</h2><div class="reply">{reply}</div>',
            unsafe_allow_html=True,
        )