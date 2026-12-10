<p align="center">
  <img src="docs/images/banner.jpg" alt="SAARTHI: your service desk, guided by reason" width="100%">
</p>

# SAARTHI

**ServiceNow Analytics and AI Reasoning for Ticket Handling and Insights**

SAARTHI is an AI assistant for your ServiceNow instance. Ask questions in plain English and it will answer, look up records, or analyse your incident data, with charts where they help.

> *Saarthi* (सारथी) means "charioteer", the guide who steers. That is the idea: help service-desk teams navigate their tickets with clarity.

---
## Why SAARTHI

Service desks drown in tickets, filters and reports before anyone finds the insight. SAARTHI lets you ask once and understand instantly.

<p align="center">
  <img src="docs/images/challenge.jpg" alt="Too many tickets. Too little clarity." width="85%">
</p>

___
## What it can do

| Mode | What you ask | What you get |
|---|---|---|
| **Conversation** | General questions, follow-ups, greetings | A direct answer, with chat history |
| **Analytical** | "Show incidents by priority and which has the highest volume." | Aggregated data, a written summary, and a chart (bar, pie, line) or table |
| **Operational** | "Find incidents about SAP access issues." / "Root cause analysis for INC0000601" | Live ServiceNow records, summarised, with the operation used and record count |

Every query is traced in **Langfuse**, so you can see what was asked, what came back, how long it took, and where it failed.

---

## How it works

```
User question
      │
      ▼
 Categorizer ──► conversation ─► ConversationAgent ─────────────► answer
      │
      ├────────► analytical ───► AnalyticalAgent (plan)
      │                          └► AnalyticalRetriever (ServiceNow + aggregation)
      │                             └► AnalyticalResponder ─────► answer + data + chart spec
      │
      └────────► operational ──► OperationalAgent (plan)
                                 └► OperationalRetriever (ServiceNow records)
                                    └► OperationalResponder ────► answer + records used
```

1. The **categorizer** decides whether the question is conversation, analytical or operational.
2. An **agent** turns the question into a retrieval plan.
3. A **retriever** fetches data from ServiceNow using the Table API.
4. A **responder** writes the final answer (and a chart spec for analytics).

`ServiceNowAssistant` in `main.py` ties these steps together. Both the web UI and the API call its `process_query()` method.

---

## Project layout

```
project_management/
├── main.py                  # ServiceNowAssistant: the orchestrator
├── api.py                   # FastAPI server (/chat, /health)
├── streamlit_app.py         # Streamlit chat UI (SAARTHI theme)
├── config.py                # ServiceNow credentials and base URL
├── servicenow_client.py     # ServiceNowClient: Table API wrapper
├── .env                     # Secrets and tracing keys (never commit)
└── models/
    ├── agents/              # categorization, conversational, analytical, operational
    ├── retrievers/          # analytical_retriever, operational_retriever
    └── responders/          # analytical_responder, operational_responder
```

File names for the client and the Streamlit app may differ in your copy; adjust the commands below to match.

---

## Getting started

### 1. Requirements

- Python 3.10+
- A ServiceNow instance (a free developer instance works)
- Access to the LLM provider your agents use
- A free [Langfuse](https://cloud.langfuse.com) account (optional, for tracing)

### 2. Install

```bash
pip install streamlit fastapi uvicorn pandas altair requests pydantic
pip install langfuse python-dotenv
```

Add the SDK for your LLM provider as well.

### 3. Configure

Create a `.env` file next to your code:

```env
# ServiceNow
SN_USERNAME=your-username
SN_PASSWORD=your-password
BASE_URL=https://<your-instance>.service-now.com/api/now/table

# Langfuse tracing
LANGFUSE_PUBLIC_KEY=pk-lf-...
LANGFUSE_SECRET_KEY=sk-lf-...
LANGFUSE_HOST=https://cloud.langfuse.com
```

> **Never commit `.env` or share your credentials.** If a password has been pasted anywhere public or in a chat, reset it in ServiceNow. If the password contains `^`, `$` or quotes, wrap the value in quotes in `.env`.

Make sure `config.py` reads these values, for example with `os.getenv`.

### 4. Check the ServiceNow connection

Run the client's built-in test:

```bash
python servicenow_client.py
```

You should see incident records printed. A `401` means the username, password or instance URL is wrong.

### 5. Run

**Streamlit UI**

```bash
streamlit run streamlit_app.py
```

**API server**

```bash
python api.py
```

The API listens on `http://localhost:8000`, and interactive docs are at `http://localhost:8000/docs`.

**Terminal chat**

```bash
python main.py
```

---

## API

### `POST /chat`

Request:

```json
{ "message": "how many p1 incidents" }
```

Every response uses the same envelope, success or error:

```json
{
  "status_code": 200,
  "status": "success",
  "data": {
    "success": true,
    "category": "analytical",
    "answer": "...",
    "data": {},
    "visualization": {}
  },
  "message": "request completed"
}
```

| Status | When |
|---|---|
| `200` | Query processed |
| `400` | Empty or blank message |
| `500` | The assistant failed or something unexpected crashed (`status` is `"error"`, details in `message` or `data`) |

### `GET /health`

Returns a simple status so you can check the server is up.

CORS is set up for the React frontend at `http://localhost:3000`.

---

## Observability with Langfuse

Each user query is recorded as one trace named `saarthi.process_query`, with its input, output and timing.

How it is wired in:

```python
from langfuse import observe

@observe(name="saarthi.process_query")
def process_query(self, user_query: str) -> dict:
    ...
```

`load_dotenv()` is called at the top of the entry file, before anything else, so the Langfuse keys are available.

To see it, open your project in Langfuse and go to **Tracing → Traces**.

To trace the individual steps (categorize, plan, retrieve, respond), add `@observe(name="...")` above each agent, retriever and responder method.

---

## Example questions

- *Show me the number of incidents by priority and identify which priority has the highest volume.*
- *Perform root cause analysis for incident INC0000601 and summarise the likely cause and next steps.*
- *Find incidents related to SAP access issues and summarise the recurring symptoms and common causes.*
- *Retrieve the latest change requests.*


<p align="center">
  <img src="docs/images/observability.jpg" alt="Langfuse tracing table showing saarthi.process_query traces" width="85%">
</p>

---

## Troubleshooting

| Problem | What to check |
|---|---|
| `401 User is not authenticated` | Wrong username, password or instance URL. Developer instances get reset or hibernate. Test in the browser first. |
| Traces don't show in Langfuse | Wrong keys, wrong `LANGFUSE_HOST` for your region, or `.env` not in the folder you run from. Restart after changes. |
| Streamlit shows the old chat after errors | Click **New conversation** in the sidebar to reset. |
| `curl` fails in PowerShell | Use `curl.exe`, not `curl`. |

---

## Known limitations

- Conversation history is stored in memory on the assistant object, so everyone using the same API server shares one history. Add per-session history before serving multiple users.
- The assistant is read-only against ServiceNow: it fetches and summarises records but does not create or update them.

---

## Roadmap

- React frontend (replacing Streamlit) that talks to the FastAPI server
- Per-user sessions in the API
- Step-level Langfuse tracing and LLM token and cost tracking

---

## Brand

SAARTHI uses a dark aubergine background with tangerine accents. The logo pairs the Latin "SAAR" with the Devanagari "थी", set beside a chariot mark.