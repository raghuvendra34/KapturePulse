<div align="center">

  <img src="https://placehold.co/900x220/0F172A/F8FAFC?text=KapturePulse+AI+%E2%80%94+Agentic+CX+%26+SLA+Operations+Console&font=playfair-display" alt="KapturePulse AI Banner" width="100%" />

  <h1>⚡ KapturePulse AI</h1>
  <p>
    <strong>Enterprise Agentic CX & Real-Time SLA Operations Console for High-Complexity BFSI, Retail, and E-Commerce Workflows</strong>
  </p>

  <p>
    <a href="https://github.com/raghuvendra34/KapturePulse/stargazers">
      <img src="https://img.shields.io/github/stars/raghuvendra34/KapturePulse?style=for-the-badge&color=0F172A" alt="Stars" />
    </a>
    <a href="https://github.com/raghuvendra34/KapturePulse/blob/main/LICENSE">
      <img src="https://img.shields.io/badge/License-MIT-1E293B?style=for-the-badge" alt="License" />
    </a>
    <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
    <img src="https://img.shields.io/badge/LangGraph-Orchestration-059669?style=for-the-badge" alt="LangGraph" />
    <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
    <img src="https://img.shields.io/badge/Gemini-AI_Engine-4285F4?style=for-the-badge&logo=google&logoColor=white" alt="Gemini" />
    <img src="https://img.shields.io/badge/DeepEval-Evaluated-7C3AED?style=for-the-badge" alt="DeepEval" />
  </p>

  <p>
    <a href="#-about-the-project">About</a> •
    <a href="#-key-features">Features</a> •
    <a href="#-architecture--how-it-works">Architecture</a> •
    <a href="#-evaluation-deepeval">Evaluation</a> •
    <a href="#-getting-started">Getting Started</a> •
    <a href="#-usage">Usage</a> •
    <a href="#-roadmap">Roadmap</a>
  </p>

</div>

---

## 🎯 About The Project

Enterprise customer experience operations across **BFSI, Retail, and E-Commerce** break down when unstructured multilingual customer complaints collide with brittle third-party ERP webhooks, strict SLA countdowns, and high-stakes financial compliance rules. Standard chatbots either hallucinate policy exceptions or blindly dump every ticket onto L2 human agents.

**KapturePulse AI** bridges **AI Delivery** and **CX Platform Operations** in a unified agentic resolution engine. It triages Hinglish and English customer queries, recovers from intermittent `HTTP 504` ERP gateway timeouts via automated retries, enforces domain-filtered SOP guardrails via `FAISS` RAG, and routes tickets between autonomous First Contact Resolution (FCR) and SLA-critical L2 human escalations.

<div align="center">
  <img src="assets/demo.png" alt="KapturePulse AI Console Demo" width="95%" />
  <br />
  <sub><i>Dual-pane Omnichannel Customer Input & Live AI Delivery / SLA Telemetry Console</i></sub>
</div>

---

## ✨ Key Features

- **🌐 Omnichannel Hinglish & English Triage:** Accurately interprets code-mixed Indian enterprise queries (e.g., *"Mera payment kat gaya hai but order stuck dikha raha hai!"*) alongside formal English financial disputes.
- **🛡️ Enterprise SOP RAG:** Pairs `FAISS` vector search with `all-MiniLM-L6-v2` embeddings to retrieve E-Commerce auto-refund rules, BFSI fraud protocols, and integration retry SOPs.
- **🔄 Automated ERP & Webhook Failure Recovery:** Detects upstream `HTTP 504` gateway timeouts in real time and executes retries before logging structured P1 Ops incidents—cutting Mean Time to Resolution (MTTR).
- **⚖️ Financial Threshold Guardrails:** Autonomously executes low-value stuck-payment refunds (`≤ ₹2,000`) for immediate First Contact Resolution (FCR) while blocking high-value BFSI debits (`> ₹2,000`) for mandatory supervisor review.
- **🚨 SLA-Aware L2 Escalation & RCA Synthesis:** Uses `LangGraph` and `Gemini` to track critical SLA windows (e.g., `4m SLA Critical`) and generate both empathetic customer updates and structured Root Cause Analysis (RCA) notes.
- **🧪 Automated DeepEval Evaluation Suite:** Benchmarks KapturePulse end-to-end across 9 deterministic & LLM-as-a-judge scenarios (`Faithfulness`, `AnswerRelevancy`, `ContextualPrecision`, `ContextualRecall`, and custom `GEval` policy compliance) using Groq as judge.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Agent Orchestration** | `LangGraph`, `LangChain` | Stateful multi-node execution graph (`fetch_api` → `resolve`) |
| **LLM Reasoning** | `Gemini` (`langchain-google-genai`) | Empathy-calibrated customer responses & structured L2 RCA drafting |
| **Semantic SOP RAG** | `FAISS`, `Sentence-Transformers` | Retrieval over enterprise E-Commerce, BFSI & Ops SOPs (`all-MiniLM-L6-v2`) |
| **Enterprise API & Simulator** | `FastAPI`, `Uvicorn`, `Pydantic` | RESTful order/ledger service with stochastic `HTTP 504` webhook fault injection |
| **Ops & CX Console** | `Streamlit` | Editorial dual-view dashboard with real-time SLA badges and API telemetry logs |
| **Evaluation & Guardrails** | `DeepEval`, `Groq` (auto-rotated RPD judges), `pytest` | Deterministic regression checks & LLM-as-a-judge RAG/policy benchmarking |

---

## 🏗️ Architecture / How It Works

```mermaid
flowchart TD
    A["Customer Input<br/>(Hinglish / English Ticket)"] --> B["Streamlit Dual-Pane Console<br/>(app.py)"]
    B --> C["LangGraph Orchestrator<br/>(agent.py)"]
    
    subgraph Node1["Node 1: Resilient API & Webhook Layer"]
        C --> D["FastAPI Enterprise ERP Mock<br/>GET /api/v1/orders/{order_id}"]
        D -- "HTTP 504 Timeout" --> E["Retry Loop<br/>(Up to 3 Attempts)"]
        E --> D
    end

    D -- "HTTP 200 Order Payload" --> F["Node 2: Enterprise SOP RAG<br/>(FAISS + all-MiniLM-L6-v2)"]
    
    F --> G{"Financial & Policy<br/>Guardrail Check"}
    G -- "Amount ≤ ₹2,000 &<br/>PAYMENT_STUCK" --> H["Autonomous Execution<br/>POST /api/v1/refund"]
    H --> I["✅ AUTO-RESOLVED (FCR)<br/>SLA Safe"]
    
    G -- "Amount > ₹2,000 or<br/>BFSI Disputed Txn" --> J["Gemini L2 Escalation &<br/>RCA Generator"]
    J --> K["🚨 ESCALATED TO L2 OPS<br/>4m SLA Critical"]

    style A fill:#0F172A,color:#F8FAFC,stroke:#334155
    style I fill:#065F46,color:#ECFDF5,stroke:#10B981
    style K fill:#991B1B,color:#FEF2F2,stroke:#EF4444
```

---

## 🧪 Evaluation (DeepEval)

KapturePulse includes a reproducible evaluation harness inside [`evals/`](evals/) covering **9 scenarios**: Hinglish & English E-Commerce stuck payments, transient & persistent `HTTP 504` timeouts, BFSI unauthorized debits, the exact `₹2,000` boundary, and high-value E-Commerce (`₹5,000`) escalations.

- **Agent Under Test:** `gemini:gemini-3.5-flash-lite` *(real `cx_graph` + metadata-filtered `FAISS` + FastAPI `TestClient` with isolated order fixtures)*
- **Judge Models:** `Groq` via custom `DeepEvalBaseLLM` wrapper ([`evals/groq_judge.py`](evals/groq_judge.py)) — baseline ran on `qwen/qwen3.8-27b`; post-fix ran with automatic RPD rotation (`openai/gpt-oss-120b` → `qwen/qwen3.8-27b` → `openai/gpt-oss-20b`).

### Before → After Benchmark Results

| Metric | Before (`baseline_before.md`) | After (`latest.md`) | Change |
| :--- | :---: | :---: | :---: |
| **Deterministic Checks** *(esc, SOP, retries, refund guardrail)* | **4 / 9** | **9 / 9** | **+5 cases** |
| `FaithfulnessMetric` | **0.938** (7 / 8) | **1.000** (8 / 8\*\*) | **+0.062** |
| `AnswerRelevancyMetric` | **0.669** (6 / 9) | **0.793** (6 / 9) | **+0.124** |
| `ContextualPrecisionMetric` | **0.750** (6 / 8) | **1.000** (9 / 9) | **+0.250** |
| `ContextualRecallMetric` | **0.286** (2 / 7) | **0.574** (4 / 9) | **+0.288** |
| `Policy & Guardrail Compliance` (`GEval`) | **0.412** (2 / 8) | **0.956** (9 / 9) | **+0.544** |

### Why Earlier Runs Had 9 Scenarios but Only 8 Scored
Each DeepEval metric makes multiple internal judge calls (statement extraction, verdicts, reasoning). Running **9 scenarios × 5 metrics** triggers **~100–115 Groq calls**, which slightly exceeds Groq's free-tier cap of **100 requests/day (`RPD`) per model**.
- In the first `openai/gpt-oss-120b` baseline, scenario #9 (`ecom_high_value_5000`) hit `429 RPD`, leaving **8/9 scored**.
- In the single-model `qwen/qwen3.8-27b` baseline, 5 individual metric calls hit `429 RPD` (`7–9` scored per metric; error rows are excluded from clean averages).
- In the post-fix run, automatic **RPD model rotation** in [`evals/groq_judge.py`](evals/groq_judge.py) scored **9/9** on 4 of 5 metrics (`\*\*`1 `Faithfulness` call on `bfsi_902_hinglish` returned a single `json_validate_failed` empty JSON error from `qwen/qwen3.8-27b`, leaving `8/9` scored there).

<details>
<summary><b>🔧 View Defects Exposed by DeepEval & What Was Fixed</b></summary>

1. **Boundary Policy Contradiction (`boundary_ecom_2000`):** Changed `amount <= 2000` to strictly `amount < 2000` (matching *"under INR 2000"*). Exact `₹2,000` orders now escalate for manual review instead of auto-refunding (`Faithfulness: 0.00 → 1.00`).
2. **Unfiltered RAG Misretrievals (`bfsi_902_hinglish`, `erp_down_901`, `erp_down_902`, `ecom_high_value_5000`):** Replaced raw string-concatenated search with real `FAISS` metadata filtering (`sop_type`: `ecommerce_auto_refund`, `high_value_escalation`, `integration_504`), lifting `ContextualPrecision` to **`1.000` (9/9)** and deterministic checks to **`9/9`**.
3. **Gemini 4.x Content-Block Bug (`agent.py`):** Added `_to_text()` to extract plain text from `[{'type': 'text', ...}]` responses and passed `order_id` explicitly in the prompt (removing `[Order ID]` placeholders).
4. **Customer-Facing Outage & Auto-Refund Replies:** Rewrote hardcoded ERP `504` and auto-refund messages to be empathetic, cite the matched SOP, and note `HTTP 504` retry recovery — lifting `Policy & Guardrail Compliance` from **`0.412 → 0.956` (9/9)**.
5. **Retry Backoff, Error Handling & Dynamic SLA UI:** Switched `fetch_with_retry` to exponential backoff with `requests.RequestException` handling, removed the deprecated `transport` kwarg warning, and updated `app.py` to display the order's actual `sla_mins` instead of hardcoding `4 minutes left`.

</details>

<sub><i>Full reports: [`evals/results/baseline_before.md`](evals/results/baseline_before.md) (before) • [`evals/results/latest.md`](evals/results/latest.md) (after).</i></sub>

### Run the Evaluation Suite

```bash
# Full DeepEval + Groq evaluation (requires GROQ_API_KEY in .env)
python3 evals/run_eval.py --mode all

# Alternate Groq judge model or smaller slice to stay under 100 RPD
python3 evals/run_eval.py --mode all --judge-model qwen/qwen3.8-27b
python3 evals/run_eval.py --mode core --judge-model openai/gpt-oss-20b

# Fast deterministic + FAISS check only (no API calls required)
python3 evals/run_eval.py --deterministic-only

# Pytest / DeepEval CLI runner
deepeval test run evals/test_kapturepulse_deepeval.py
```

---

## 🚀 Getting Started

### Prerequisites
- **Python 3.11+** (compatible with Python 3.9+)
- A **Google Gemini API Key** from [Google AI Studio](https://aistudio.google.com/)
- *(Optional)* A **Groq API Key** from [Groq Console](https://console.groq.com/) to run the DeepEval LLM-as-a-judge suite

### Installation & Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/raghuvendra34/KapturePulse.git
   cd KapturePulse
   ```

2. **Create and activate a virtual environment**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   *(To run evaluations, also install `pip install deepeval groq langchain-groq pytest`.)*

4. **Configure environment variables**
   ```bash
   cat << 'EOF' > .env
   GOOGLE_API_KEY="your_actual_gemini_api_key"
   GROQ_API_KEY="your_optional_groq_api_key"
   EOF
   ```

---

## 💻 Usage

KapturePulse AI runs as two decoupled services: the **Enterprise ERP & Webhook Simulator** (`backend.py`) and the **Agentic CX & Ops Console** (`app.py`).

### 1. Start the FastAPI Enterprise Backend (Terminal 1)
```bash
uvicorn backend:app --reload
```
- Interactive Swagger API Docs available at: `http://127.0.0.1:8000/docs`

### 2. Launch the Streamlit Ops Console (Terminal 2)
```bash
source .venv/bin/activate
streamlit run app.py
```
- Console UI opens automatically at: `http://localhost:8501`

<details>
<summary><b>📋 View Built-In Enterprise Test Scenarios & Sample Telemetry</b></summary>

#### Scenario A: E-Commerce Stuck Payment (`ORD-901`)
- **Customer Input:** `"Mera payment kat gaya hai but order stuck dikha raha hai!"`
- **Order Context:** `₹1,450 | Domain: E-Commerce | Status: PAYMENT_STUCK | SLA: 12m`
- **Agent Execution:** Retries any transient `HTTP 504` webhook error, matches the E-Commerce `< ₹2,000` SOP, calls `POST /api/v1/refund`, and marks the ticket **`AUTO-RESOLVED (FCR)`**.

#### Scenario B: BFSI High-Value Fraud Dispute (`ORD-902`)
- **Customer Input:** `"Unauthorized ₹18,500 debit on my card, block & refund immediately!"`
- **Order Context:** `₹18,500 | Domain: BFSI | Status: DISPUTED_TXN | SLA: 4m`
- **Agent Execution:** Blocks auto-refund via financial threshold guardrail, retrieves the BFSI `> ₹2,000` SOP, flags **`ESCALATED TO L2 OPS (4m SLA Critical)`**, and drafts a customer reassurance notice alongside a structured P1 RCA ticket.

</details>

---

## 🗺️ Roadmap

- [x] Stateful `LangGraph` triage & resolution pipeline with retry logic
- [x] `FAISS` vector retrieval over E-Commerce, BFSI, and Integration SOPs
- [x] Editorial dual-pane `Streamlit` UI with real-time SLA and HTTP telemetry
- [x] Automated `DeepEval` + `Groq` evaluation harness (`evals/`) with baseline scorecard
- [x] Fixed DeepEval-flagged gaps: strict metadata filtering, `< ₹2,000` boundary check, plain-text Gemini output extraction, exponential backoff, dynamic SLA display, and empathetic `504`/auto-refund replies (`4/9 → 9/9` deterministic, `Policy GEval: 0.412 → 0.956`)
- [ ] Live browser voice ingestion (`Whisper` / `Sarvam AI` STT) for omnichannel voice-to-ticket resolution
- [ ] Model Context Protocol (MCP) server wrapper for plug-and-play enterprise CRM/ERP connectors
- [ ] Live SLA countdown ticker and webhook replay queue in the Ops Console

---

## 🤝 Contributing & License

Contributions, issues, and feature requests are welcome! Feel free to fork the repository and submit a pull request.

1. Fork the Project
2. Create your Feature Branch (`git checkout -b feature/voice-triage`)
3. Commit your Changes (`git commit -m 'feat: add Sarvam AI voice input'`)
4. Push to the Branch (`git push origin feature/voice-triage`)
5. Open a Pull Request

Distributed under the **MIT License**. Built by [Raghuvendra Kumar](https://github.com/raghuvendra34).
