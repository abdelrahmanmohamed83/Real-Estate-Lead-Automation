# AI-Powered Real Estate Lead Automation (Havenly)

An AI-powered real estate lead qualification, CRM synchronization, notification, and follow-up automation service built with **FastAPI**, **LangGraph**, **Google Gemini**, **HubSpot CRM**, **APScheduler**, and **Telegram**, paired with a web enquiry UI (**Havenly**).

---

## Features

- **Web Enquiry Frontend (`Havenly`)**: Clean, responsive landing page and lead capture form served directly by FastAPI at `/`.
- **LangGraph Lead Processing Pipeline**:
  1. **Validation**: Ensures non-empty name and message, and validates phone numbers (`10–15` digits, optional leading `+`).
  2. **AI Requirement Extraction**: Uses Google Gemini (`gemini-3.5-flash` via `langchain-google-genai`) with structured output (`ExtractedLead`) to extract `intent`, `property_type`, `location`, `bedrooms`, `budget`, `currency`, and `move_in_time`.
  3. **Deterministic Lead Scoring**: Calculates a qualification score (`0–100`) and assigns a priority (`HIGH`, `MEDIUM`, or `LOW`).
  4. **HubSpot CRM Sync**: Searches for an existing contact by email—updating it if found, or creating a new contact with `hs_lead_status = "NEW"` if not.
  5. **Automated Follow-Up Scheduling**: Schedules a persistent follow-up job in SQLite (`followups.sqlite`) via APScheduler when a new contact is created. If the contact's `hs_lead_status` is still `"NEW"` when the timer fires, a reminder is sent to Telegram.
  6. **Instant Telegram Alerts**: Sends a formatted lead summary (contact details, extracted requirements, score, priority, CRM status, and HubSpot contact ID) to a configured Telegram chat.

---

## Architecture & Workflow

```text
POST /leads (IncomingLead)
        │
        ▼
 [ validation ] ──(invalid)──▶ END
        │
     (valid)
        ▼
 [ extraction ]  (Gemini structured output → ExtractedLead)
        │
        ▼
  [ scoring ]    (Rule-based score 0–100 & priority HIGH/MEDIUM/LOW)
        │
        ▼
    [ crm ]      (HubSpot lookup by email → update or create contact)
        │          └─ if created: schedule APScheduler follow-up job
        ▼
[ notification ] (Send formatted lead summary via Telegram Bot API)
        │
        ▼
       END
```

### Scoring Rules

| Criterion | Points |
| --- | --- |
| `budget` provided (`not None`) | +30 |
| `move_in_time` provided | +30 |
| `location` provided | +20 |
| `property_type` provided | +20 |
| **Total** | **0–100** |

- **HIGH**: score `>= 80`
- **MEDIUM**: score `50–79`
- **LOW**: score `< 50`

---

## Project Structure

```text
.
├── app/
│   ├── __init__.py
│   ├── main.py                       # FastAPI app, lifespan scheduler, routes (/, /health, /leads)
│   ├── core/
│   │   ├── config.py                 # Loads .env settings and defaults
│   │   └── logger.py                 # Console + file logging (logs/app.log)
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── lead.py                   # Pydantic models: IncomingLead, ExtractedLead, LeadScore
│   ├── services/
│   │   ├── hubspot_service.py        # HubSpot CRM v3 contacts API client
│   │   ├── llm_service.py            # Gemini ChatGoogleGenerativeAI + structured output
│   │   ├── scheduler_service.py      # APScheduler + SQLAlchemyJobStore follow-up reminders
│   │   └── telegram_service.py       # Telegram Bot API message sender
│   ├── static/
│   │   ├── index.html                # Havenly lead enquiry UI
│   │   ├── app.js                    # Form validation & POST /leads submission
│   │   └── styles.css                # Styling & responsive layout
│   └── Workflow/
│       ├── graph.py                  # Compiled LangGraph StateGraph (lead_graph)
│       ├── nodes.py                  # validation, extraction, scoring, crm, notification nodes
│       └── state.py                  # LeadState TypedDict definition
├── test/
│   ├── testgemini.py                 # Direct Gemini structured extraction test
│   ├── testgraph.py                  # End-to-end API test against running FastAPI server
│   ├── testhubspot.py                # Direct HubSpot contact creation check
│   ├── testschema.py                 # Pydantic schema instantiation check
│   ├── teststate.py                  # LeadState structure check
│   └── testtelegram.py               # Direct Telegram notification check
├── .gitignore
└── README.md
```

---

## Prerequisites

- **Python 3.12+**
- A **Google Gemini API key**
- A **HubSpot Private App Access Token** with CRM contacts read/write scopes (and a custom contact property named `lead_intent`)
- A **Telegram Bot Token** and target **Chat ID**

### Python Packages

Core libraries used in the project:
- `fastapi` & `uvicorn`
- `langgraph`, `langchain`, `langchain-google-genai`
- `pydantic`, `python-dotenv`, `requests`
- `apscheduler`, `sqlalchemy`

---

## Setup & Configuration

1. **Clone the repository**
   ```bash
   git clone https://github.com/abdelrahmanmohamed83/Real-Estate-Lead-Automation.git
   cd Real-Estate-Lead-Automation
   ```

2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   # macOS / Linux
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install fastapi uvicorn langgraph langchain langchain-google-genai pydantic python-dotenv requests apscheduler sqlalchemy
   ```

4. **Create a `.env` file in the project root**
   ```env
   GOOGLE_API_KEY=your_google_api_key
   HUBSPOT_ACCESS_TOKEN=your_hubspot_private_app_token
   TELEGRAM_BOT_TOKEN=your_telegram_bot_token
   TELEGRAM_CHAT_ID=your_telegram_chat_id
   FOLLOWUP_DELAY_MINUTES=1440
   ```
   > **Tip:** `FOLLOWUP_DELAY_MINUTES` defaults to `1440` (24 hours). Set it to `1` during local testing to verify follow-up reminders quickly.

5. **Configure HubSpot**
   Ensure your HubSpot Contacts object includes the custom property `lead_intent` (used when creating and updating contacts in `app/services/hubspot_service.py`).

---

## Running the Application

Start the FastAPI server with Uvicorn from the project root:

```bash
uvicorn app.main:app --reload
```

- **Web UI (Havenly)**: [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
- **Interactive API Docs (Swagger UI)**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **Health Check**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)

---

## API Reference

### `GET /health`
Returns service health status:
```json
{
  "status": "healthy"
}
```

### `POST /leads`
Processes an incoming real estate lead through the LangGraph pipeline.

**Request Body:**
```json
{
  "name": "Ahmed Hassan",
  "phone": "01012345678",
  "email": "ahmed@example.com",
  "message": "I want to buy a 3-bedroom apartment in Alexandria. My budget is 5 million EGP and I want to move in within 2 months."
}
```
- `email` is optional (`null` if omitted).
- `phone` must match `\+?\d{10,15}` to pass workflow validation.

**Response (`200 OK`):**
```json
{
  "message": "Lead processed successfully",
  "crm_status": "created",
  "crm_contact_id": "123456789",
  "score": 100,
  "priority": "HIGH",
  "notification_status": "sent"
}
```
*(If validation fails, the workflow terminates early and returns `null` for downstream fields.)*

---

## Verification Scripts

The `test/` directory contains standalone scripts for testing individual integrations and the end-to-end API flow:

```bash
# Schema and state checks
python -m test.testschema
python -m test.teststate

# Integration checks (require valid .env credentials)
python -m test.testgemini
python -m test.testhubspot
python -m test.testtelegram

# End-to-end test (requires the FastAPI server to be running)
python -m test.testgraph
```

Logs are written to both stdout and `logs/app.log`, and scheduled follow-up jobs are persisted in `followups.sqlite`.
