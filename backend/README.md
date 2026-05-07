# GJ 5 Fashion — Voice AI Receptionist Backend

<div align="center">

**Production-grade FastAPI backend powering an AI voice receptionist for a premium wedding clothing business.**

`Python 3.12` · `FastAPI` · `Supabase` · `Retell AI` · `Pydantic v2`

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Architecture](#-architecture)
- [Folder Structure](#-folder-structure)
- [Quick Start](#-quick-start)
- [Environment Variables](#-environment-variables)
- [Database Setup](#-database-setup)
- [API Reference](#-api-reference)
- [Retell AI Integration](#-retell-ai-integration)
- [How It Works (User Perspective)](#-how-it-works-user-perspective)
- [Technical Deep Dive](#-technical-deep-dive)
- [Testing](#-testing)
- [Deployment](#-deployment)
- [Future Roadmap](#-future-roadmap)

---

## 🎯 Overview

### What Is This?

GJ 5 Fashion is a premium wedding clothing business with branches across Gujarat. This backend powers an **AI voice receptionist** that can:

- **Answer phone calls** from customers asking about branches, pricing, and availability
- **Check inventory** in real-time (e.g. "Do you have Sherwani in size XL?")
- **Capture leads** automatically from conversations
- **Book appointments** for store visits
- **Make outbound calls** for follow-ups and reminders
- **Provide web-based calling** via a website widget

### Who Is This For?

| User | How They Interact |
|------|-------------------|
| **Customers** | Call the business phone number → AI answers, helps them, books appointments |
| **Business Owner** | Dashboard APIs to view leads, calls, appointments |
| **Developers** | REST APIs + Retell AI integration for extending the system |
| **AI Agent (Retell)** | Calls function endpoints during live conversations to fetch real data |

---

## 🏗️ Architecture

```
                    ┌─────────────────────────────────────────────┐
                    │              CUSTOMER                       │
                    │   (Phone Call / Website Widget / WhatsApp)  │
                    └──────────────┬──────────────────────────────┘
                                   │
                    ┌──────────────▼──────────────────────────────┐
                    │           RETELL AI PLATFORM                │
                    │   (Voice Agent + Speech-to-Text + TTS)      │
                    └──────┬───────────────────────┬──────────────┘
                           │                       │
              INBOUND      │                       │  OUTBOUND
           (Retell → You)  │                       │  (You → Retell)
                           │                       │
         ┌─────────────────▼─────┐   ┌─────────────▼──────────────┐
         │  POST /retell/webhook │   │  POST /calls/phone         │
         │  POST /retell/        │   │  POST /calls/web           │
         │       function-call   │   │  GET  /calls/{id}          │
         └─────────┬─────────────┘   │  GET  /calls               │
                   │                 └─────────────────────────────┘
                   │
         ┌─────────▼─────────────────────────────────────────────┐
         │              FASTAPI BACKEND (this repo)              │
         │                                                       │
         │  Routes → Services → Supabase (PostgreSQL)            │
         │                                                       │
         │  GET  /branches         POST /save-lead               │
         │  GET  /branch-timing    POST /book-appointment        │
         │  GET  /collection-price GET  /health                  │
         │  GET  /check-size                                     │
         └─────────────────────────┬─────────────────────────────┘
                                   │
                    ┌──────────────▼──────────────────────────────┐
                    │         SUPABASE (PostgreSQL)               │
                    │                                             │
                    │  branches · collections · inventory         │
                    │  leads · appointments                       │
                    └─────────────────────────────────────────────┘
```

---

## 📁 Folder Structure

```
backend/
├── main.py                          # Entry point — starts uvicorn server
├── requirements.txt                 # Pinned Python dependencies
├── .env                             # Environment variables (not committed)
├── README.md                        # This file
│
├── app/
│   ├── __init__.py                  # App factory (create_app)
│   │
│   ├── core/                        # Foundation layer
│   │   ├── config.py                # Pydantic settings (loads .env)
│   │   ├── logger.py                # Loguru structured logging
│   │   └── security.py              # API key validation placeholder
│   │
│   ├── db/                          # Database layer
│   │   └── supabase_client.py       # Singleton Supabase client
│   │
│   ├── constants/                   # No magic strings
│   │   └── constants.py             # Cities, categories, messages, table names
│   │
│   ├── models/                      # Internal data models
│   │   └── models.py                # Branch, Collection, Inventory, Lead, Appointment
│   │
│   ├── schemas/                     # API contracts (decoupled from models)
│   │   ├── request.py               # SaveLeadRequest, BookAppointmentRequest
│   │   ├── response.py              # APIResponse envelope + typed responses
│   │   ├── retell.py                # Retell webhook + function call schemas
│   │   └── calls.py                 # Phone/web call creation schemas
│   │
│   ├── routes/                      # Thin HTTP handlers (no business logic)
│   │   ├── branches.py              # GET /branches, /branch-timing
│   │   ├── collections.py           # GET /collection-price
│   │   ├── inventory.py             # GET /check-size
│   │   ├── leads.py                 # POST /save-lead
│   │   ├── appointments.py          # POST /book-appointment
│   │   ├── retell.py                # POST /retell/webhook, /function-call
│   │   └── calls.py                 # POST /calls/phone, /calls/web
│   │
│   ├── services/                    # Business logic layer
│   │   ├── branch_service.py        # Branch queries
│   │   ├── collection_service.py    # Pricing queries
│   │   ├── inventory_service.py     # Size availability checks
│   │   ├── lead_service.py          # Lead capture + phone validation
│   │   ├── appointment_service.py   # Appointment booking + validation
│   │   ├── retell_service.py        # Webhook events + function dispatcher
│   │   └── retell_api_client.py     # Outbound calls via Retell SDK
│   │
│   ├── utils/                       # Shared helpers
│   │   ├── response_formatter.py    # success_response / error_response
│   │   ├── date_utils.py            # Date parsing, future-date validation
│   │   ├── phone_validator.py       # E.164 validation via phonenumbers
│   │   └── exceptions.py            # Domain exception hierarchy
│   │
│   ├── middleware/                   # Request pipeline
│   │   ├── request_logger.py        # Logs method, path, status, duration
│   │   └── error_handler.py         # Global exception → JSON response
│   │
│   └── dependencies/                # FastAPI Depends() providers
│       ├── database.py              # Supabase client injection
│       ├── auth.py                  # Auth placeholder
│       ├── validators.py            # City/category query validators
│       └── retell_auth.py           # X-Retell-Signature verification
│
└── tests/
    ├── test_api.py                  # Integration tests for all endpoints
    └── test_utils.py               # Unit tests for utilities
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- A [Supabase](https://supabase.com) project (free tier works)
- A [Retell AI](https://retellai.com) account (for voice features)

### 1. Clone & Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux
pip install -r requirements.txt
```

### 2. Configure Environment

Edit `.env` with your credentials (see [Environment Variables](#-environment-variables)).

### 3. Setup Database

Run the following SQL in your Supabase SQL Editor to create tables and seed data:

```sql
-- =========================
-- BRANCHES TABLE
-- =========================
CREATE TABLE branches (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    city TEXT NOT NULL,
    address TEXT NOT NULL,
    open_time TEXT NOT NULL,
    close_time TEXT NOT NULL,
    phone TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO branches (city, address, open_time, close_time, phone) VALUES
('Ahmedabad', 'CG Road, Ahmedabad', '10:00 AM', '9:00 PM', '+91 9876543210'),
('Surat', 'Ring Road, Surat', '10:00 AM', '9:00 PM', '+91 9876543211'),
('Rajkot', 'Kalawad Road, Rajkot', '10:00 AM', '9:00 PM', '+91 9876543212');

-- =========================
-- COLLECTIONS TABLE
-- =========================
CREATE TABLE collections (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    category TEXT NOT NULL,
    starting_price INTEGER NOT NULL,
    available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO collections (category, starting_price, available) VALUES
('Sherwani', 15000, TRUE),
('Bridal Lehenga', 40000, TRUE),
('Kurta', 3000, TRUE),
('Indo Western', 12000, TRUE);

-- =========================
-- INVENTORY TABLE
-- =========================
CREATE TABLE inventory (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    category TEXT NOT NULL,
    size TEXT NOT NULL,
    available BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW()
);

INSERT INTO inventory (category, size, available) VALUES
('Sherwani', 'XL', TRUE),
('Sherwani', 'L', TRUE),
('Sherwani', 'M', FALSE),
('Bridal Lehenga', 'Free Size', TRUE);

-- =========================
-- LEADS TABLE
-- =========================
CREATE TABLE leads (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    customer_name TEXT,
    phone TEXT,
    budget TEXT,
    wedding_date TEXT,
    created_at TIMESTAMP DEFAULT NOW()
);

-- =========================
-- APPOINTMENTS TABLE
-- =========================
CREATE TABLE appointments (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    customer_name TEXT NOT NULL,
    phone TEXT NOT NULL,
    branch_city TEXT NOT NULL,
    appointment_date TEXT NOT NULL,
    appointment_time TEXT NOT NULL,
    notes TEXT,
    status TEXT DEFAULT 'scheduled',
    created_at TIMESTAMP DEFAULT NOW()
);
```

### 4. Run

```bash
python main.py
```

Open **http://localhost:8000/docs** for interactive Swagger UI.

---

## 🔐 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `SUPABASE_URL` | ✅ | Your Supabase project URL |
| `SUPABASE_KEY` | ✅ | Supabase anon/service key |
| `RETELL_API_KEY` | For calls | Retell AI API key |
| `RETELL_WEBHOOK_SECRET` | For security | Verifies webhook signatures |
| `RETELL_AGENT_ID` | For calls | Default Retell voice agent ID |
| `RETELL_FROM_NUMBER` | For outbound | Your Retell-managed phone number |
| `RETELL_FUNCTION_CALL_URL` | For tools | Your public endpoint URL |
| `APP_ENV` | No | `development` or `production` |
| `DEBUG` | No | `true` enables hot-reload |
| `LOG_LEVEL` | No | `DEBUG`, `INFO`, `WARNING`, `ERROR` |
| `ALLOWED_ORIGINS` | No | Comma-separated CORS origins |

---

## 🗄️ Database Setup

### Tables

| Table | Purpose | Key Columns |
|-------|---------|-------------|
| `branches` | Store locations | city, address, open_time, close_time, phone |
| `collections` | Clothing categories | category, starting_price, available |
| `inventory` | Size stock levels | category, size, available |
| `leads` | Customer leads | customer_name, phone, budget, wedding_date |
| `appointments` | Booked visits | customer_name, phone, branch_city, date, time, status |

### Seed Data

The database comes pre-seeded with:
- **3 branches**: Ahmedabad, Surat, Rajkot
- **4 collections**: Sherwani (₹15,000), Bridal Lehenga (₹40,000), Kurta (₹3,000), Indo Western (₹12,000)
- **4 inventory records**: Various sizes for Sherwani and Bridal Lehenga

---

## 📡 API Reference

All business endpoints are prefixed with `/api/v1`. Every response uses a unified envelope:

```json
{
  "success": true,
  "message": "Human-readable status",
  "data": { ... }
}
```

### Business APIs

| Method | Endpoint | Description | Query Params |
|--------|----------|-------------|--------------|
| `GET` | `/api/v1/branches` | List all branches | — |
| `GET` | `/api/v1/branch-timing` | Branch hours | `city` (required) |
| `GET` | `/api/v1/collection-price` | Starting price | `category` (required) |
| `GET` | `/api/v1/check-size` | Size availability | `category`, `size` (both required) |
| `POST` | `/api/v1/save-lead` | Capture lead | JSON body |
| `POST` | `/api/v1/book-appointment` | Book visit | JSON body |

### Retell AI Endpoints (Inbound)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/retell/webhook` | Receives call lifecycle events |
| `POST` | `/api/v1/retell/function-call` | Receives AI tool invocations |
| `GET` | `/api/v1/retell/tools` | Returns tool definitions for Retell Dashboard |

### Call Management (Outbound)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/calls/phone` | Initiate outbound phone call |
| `POST` | `/api/v1/calls/web` | Create web call (returns access_token) |
| `GET` | `/api/v1/calls/{call_id}` | Get call details + transcript |
| `GET` | `/api/v1/calls` | List recent calls |

### System

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/docs` | Swagger UI |
| `GET` | `/redoc` | ReDoc |

### Example Requests & Responses

<details>
<summary><strong>GET /api/v1/branches</strong></summary>

```json
{
  "success": true,
  "message": "Branches retrieved successfully.",
  "data": [
    {
      "id": "a1b2c3...",
      "city": "Ahmedabad",
      "address": "CG Road, Ahmedabad",
      "open_time": "10:00 AM",
      "close_time": "9:00 PM",
      "phone": "+91 9876543210"
    }
  ]
}
```
</details>

<details>
<summary><strong>GET /api/v1/branch-timing?city=Ahmedabad</strong></summary>

```json
{
  "success": true,
  "message": "Branch timing retrieved successfully.",
  "data": {
    "city": "Ahmedabad",
    "open_time": "10:00 AM",
    "close_time": "9:00 PM"
  }
}
```
</details>

<details>
<summary><strong>GET /api/v1/collection-price?category=sherwani</strong></summary>

```json
{
  "success": true,
  "message": "Collection price retrieved successfully.",
  "data": {
    "category": "Sherwani",
    "starting_price": 15000,
    "available": true
  }
}
```
</details>

<details>
<summary><strong>GET /api/v1/check-size?category=sherwani&size=XL</strong></summary>

```json
{
  "success": true,
  "message": "Size availability checked successfully.",
  "data": {
    "category": "Sherwani",
    "size": "XL",
    "available": true
  }
}
```
</details>

<details>
<summary><strong>POST /api/v1/save-lead</strong></summary>

Request:
```json
{
  "customer_name": "Rajesh Sharma",
  "phone": "+919876543210",
  "budget": "20000-30000",
  "wedding_date": "2026-02-14"
}
```

Response (201):
```json
{
  "success": true,
  "message": "Lead saved successfully.",
  "data": {
    "customer_name": "Rajesh Sharma",
    "phone": "+919876543210"
  }
}
```
</details>

<details>
<summary><strong>POST /api/v1/book-appointment</strong></summary>

Request:
```json
{
  "customer_name": "Priya Patel",
  "phone": "+919876543210",
  "branch_city": "Ahmedabad",
  "appointment_date": "2026-02-15",
  "appointment_time": "3:00 PM",
  "notes": "Looking for red bridal lehenga"
}
```

Response (201):
```json
{
  "success": true,
  "message": "Appointment booked successfully.",
  "data": {
    "customer_name": "Priya Patel",
    "phone": "+919876543210",
    "branch_city": "Ahmedabad",
    "appointment_date": "2026-02-15",
    "appointment_time": "3:00 PM",
    "status": "scheduled"
  }
}
```
</details>

<details>
<summary><strong>POST /api/v1/calls/phone (Outbound Call)</strong></summary>

Request:
```json
{
  "to_number": "+919876543210",
  "dynamic_variables": {
    "customer_name": "Rajesh",
    "appointment_date": "February 15"
  }
}
```

Response (201):
```json
{
  "success": true,
  "message": "Outbound phone call initiated successfully.",
  "data": {
    "call_id": "call_abc123",
    "call_type": "phone_call",
    "direction": "outbound",
    "from_number": "+1234567890",
    "to_number": "+919876543210",
    "agent_id": "agent_xyz",
    "status": "initiated"
  }
}
```
</details>

<details>
<summary><strong>POST /api/v1/calls/web (Web Call)</strong></summary>

Request:
```json
{
  "dynamic_variables": {
    "customer_name": "Website Visitor"
  }
}
```

Response (201):
```json
{
  "success": true,
  "message": "Web call created. Use the access_token with the frontend SDK.",
  "data": {
    "call_id": "call_def456",
    "access_token": "eyJhbG...",
    "call_type": "web_call",
    "agent_id": "agent_xyz"
  }
}
```

Frontend usage:
```javascript
import { RetellWebClient } from "retell-client-js-sdk";
const client = new RetellWebClient();
await client.startCall({ accessToken: "eyJhbG..." });
```
</details>

---

## 🤖 Retell AI Integration

### Setup Steps

1. **Create a Retell AI account** at [retellai.com](https://retellai.com)
2. **Create an Agent** in the Retell Dashboard
3. **Get your API key** from Settings → API Keys
4. **Configure tools** — visit `GET /api/v1/retell/tools` on your running server to get copy-paste-ready tool definitions
5. **Set webhook URL** — point to `POST /api/v1/retell/webhook` (must be HTTPS in production)
6. **Set function call URL** — point to `POST /api/v1/retell/function-call`

### Available AI Tools (6 Functions)

These are the tools the AI agent can call during a live conversation:

| Tool | What It Does | When AI Calls It |
|------|-------------|------------------|
| `get_branches` | Lists all store locations | Customer asks "Where are your stores?" |
| `get_branch_timing` | Gets store hours for a city | "What time does the Ahmedabad store open?" |
| `get_collection_price` | Gets starting price | "How much does a Sherwani cost?" |
| `check_size` | Checks size availability | "Do you have Sherwani in XL?" |
| `save_lead` | Saves customer contact info | Customer provides name and phone |
| `book_appointment` | Books a store visit | "I want to visit on February 15 at 3 PM" |

### Webhook Events

| Event | When Triggered | What Backend Does |
|-------|---------------|-------------------|
| `call_started` | Call begins | Logs caller info |
| `call_ended` | Call completes | Logs duration, stores transcript |
| `call_analyzed` | Post-call AI analysis | Stores sentiment, summary, success flag |

### Security

All incoming Retell requests are verified using the `X-Retell-Signature` header with HMAC-SHA256. In development (no `RETELL_WEBHOOK_SECRET` set), verification is skipped with a warning.

---

## 👤 How It Works (User Perspective)

### Scenario: Customer Calls the Store

```
1. Customer dials the GJ 5 Fashion phone number
2. Retell AI answers: "Welcome to GJ 5 Fashion! How can I help you today?"
3. Customer: "I'm looking for a Sherwani for my wedding"
4. AI calls → get_collection_price(category="Sherwani")
5. AI responds: "Our Sherwani collection starts at ₹15,000. Would you like to check a specific size?"
6. Customer: "Do you have XL?"
7. AI calls → check_size(category="Sherwani", size="XL")
8. AI responds: "Great news! Sherwani in XL is available. Would you like to book a visit?"
9. Customer: "Yes, I'd like to visit the Ahmedabad branch on February 15 at 3 PM"
10. AI calls → book_appointment(customer_name="...", branch_city="Ahmedabad", ...)
11. AI responds: "Your appointment is booked at our Ahmedabad branch on February 15 at 3 PM!"
12. Call ends → call_ended webhook fires → transcript saved
13. AI analysis runs → call_analyzed webhook → sentiment + summary stored
```

### Scenario: Business Makes Follow-Up Calls

```
1. Admin hits POST /api/v1/calls/phone with customer's number
2. Backend calls Retell API → outbound call initiated
3. AI agent calls the customer with personalized greeting
4. Same function-calling flow happens during the conversation
```

### Scenario: Website Visitor Uses Voice Widget

```
1. Visitor clicks "Talk to AI" button on website
2. Frontend hits POST /api/v1/calls/web → gets access_token
3. Frontend SDK starts the call using the token
4. Same AI conversation flow in the browser
```

---

## 🔧 Technical Deep Dive

### Design Principles

| Principle | Implementation |
|-----------|----------------|
| **Clean Architecture** | Routes → Services → Database (never skip layers) |
| **Separation of Concerns** | Routes validate + format, Services contain logic, DB handles queries |
| **Dependency Injection** | Supabase client + validators injected via FastAPI `Depends()` |
| **Unified Error Handling** | Domain exceptions → global handler → consistent JSON |
| **Type Safety** | Pydantic v2 models with strict validation on all inputs |
| **No Magic Strings** | All constants centralized in `constants/constants.py` |
| **Structured Logging** | Every request logged with method, path, status, duration |

### Request Lifecycle

```
Request → CORS Middleware → Request Logger → Route Handler
  → Dependency Validation (city, category, etc.)
  → Service Layer (business logic + DB queries)
  → Response Formatter (unified envelope)
  → Response with X-Process-Time-Ms header
```

### Error Handling Hierarchy

```python
GJ5Exception (base)
├── NotFoundException (404)    # Branch/collection not found
├── BadRequestException (400)  # Invalid city, past date
├── ValidationException (422)  # Invalid phone, missing fields
└── DatabaseException (500)    # Supabase query failures
```

All exceptions are caught globally and returned as:
```json
{
  "success": false,
  "message": "Human-readable error description",
  "data": null
}
```

### Key Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| `fastapi` | 0.115.0 | Web framework |
| `uvicorn` | 0.30.6 | ASGI server |
| `supabase` | 2.9.1 | Database client |
| `retell-sdk` | 4.0.0 | Retell AI outbound calls |
| `pydantic` | 2.9.2 | Data validation |
| `pydantic-settings` | 2.5.2 | Environment config |
| `loguru` | 0.7.2 | Structured logging |
| `phonenumbers` | 8.13.47 | Phone validation (E.164) |
| `python-dateutil` | 2.9.0 | Flexible date parsing |

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# Run only utility tests
pytest tests/test_utils.py -v

# Run only API tests
pytest tests/test_api.py -v
```

Tests cover:
- ✅ All 6 business API endpoints (valid + invalid inputs)
- ✅ Phone number validation and formatting
- ✅ Date parsing and future-date checks
- ✅ Response formatter structure
- ✅ Health check endpoint

---

## 🚢 Deployment

### Production Checklist

- [ ] Set `APP_ENV=production` and `DEBUG=false`
- [ ] Use a real `SUPABASE_URL` and `SUPABASE_KEY`
- [ ] Set `RETELL_WEBHOOK_SECRET` for signature verification
- [ ] Use HTTPS for all webhook/function-call URLs
- [ ] Set `ALLOWED_ORIGINS` to your frontend domain only
- [ ] Set `LOG_LEVEL=WARNING` to reduce noise

### Deploy Options

| Platform | Command |
|----------|---------|
| **Local** | `python main.py` |
| **Docker** | Build with `uvicorn main:app --host 0.0.0.0 --port 8000` |
| **Railway** | Connect repo, set env vars, auto-deploys |
| **Render** | Set start command to `uvicorn main:app --host 0.0.0.0 --port $PORT` |
| **AWS EC2** | Use gunicorn + uvicorn workers behind nginx |

### ngrok for Local Development (Voice Integration)

Since Retell AI needs to communicate with your local machine during active phone calls, you must expose your local `8000` port to the internet using ngrok.

#### 1. Install & Run ngrok
1. Download ngrok from [ngrok.com/download](https://ngrok.com/download) or install via winget (Windows): `winget install ngrok.ngrok`
2. Authenticate your ngrok agent (only required once, get token from ngrok dashboard): 
   `ngrok config add-authtoken <your-auth-token>`
3. Run ngrok pointing to your FastAPI port:
   ```bash
   ngrok http 8000
   ```

#### 2. Update Environment & Dashboard
Once ngrok starts, it will display a Forwarding URL (e.g., `https://1234abcd.ngrok-free.app`). Copy this URL.

**Update `.env` file:**
Change the `RETELL_FUNCTION_CALL_URL` in your `.env` file:
```env
RETELL_FUNCTION_CALL_URL=https://<your-ngrok-url>/api/v1/retell/function-call
```

**Update Retell Dashboard:**
1. Go to **Developer -> Webhooks** in the Retell dashboard and set the webhook URL to:
   `https://<your-ngrok-url>/api/v1/retell/webhook`
2. Go to **Custom Tools**, click **Import Tools**, and paste the JSON from your local `http://localhost:8000/api/v1/retell/tools` endpoint. Ensure the URL for each tool points to your ngrok URL.

---

## 🔮 Future Roadmap

The architecture is designed to support these additions without restructuring:

| Feature | Status | Where It Fits |
|---------|--------|---------------|
| Retell AI voice calls | ✅ Done | `services/retell_*`, `routes/retell.py`, `routes/calls.py` |
| Twilio SMS/calls | 🔜 Planned | New service + route in existing structure |
| WhatsApp API | 🔜 Planned | New service + route |
| JWT Authentication | 🔜 Planned | Expand `core/security.py` + `dependencies/auth.py` |
| Analytics Dashboard | 🔜 Planned | New routes consuming existing data |
| Multi-branch Admin | 🔜 Planned | Extend branch service with CRUD |
| AI Function Calling | ✅ Done | `services/retell_service.py` dispatcher |
| Call Recording Storage | 🔜 Planned | Extend `retell_service._handle_call_ended` |
| Appointment Reminders | 🔜 Planned | Scheduled outbound calls via `retell_api_client` |

---

## 📄 License

Private — GJ 5 Fashion © 2026
