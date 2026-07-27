# AI-First CRM HCP Module — Log Interaction Screen

> **Production-ready AI-powered CRM** for pharmaceutical sales teams to log Healthcare Professional (HCP) interactions using natural language. The AI assistant auto-fills all form fields — no manual typing required.

![Architecture](https://img.shields.io/badge/LangGraph-Agent-7c3aed?style=flat-square) ![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?style=flat-square) ![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square) ![Groq](https://img.shields.io/badge/Groq-gemma2--9b--it-f97316?style=flat-square)

---

## 📸 Application Screenshot

Split-screen CRM application:
- **Left (70%)** — HCP Interaction Form (AI-controlled, read-only)
- **Right (30%)** — AI Assistant Chat with streaming responses and tool logs

---

## 🏗️ Architecture

```
User Types Natural Language
        │
        ▼
  React Frontend (Vite + Tailwind + Redux)
        │ SSE Stream
        ▼
  FastAPI Backend (/api/v1/chat)
        │
        ▼
  LangGraph Agent (StateGraph)
    START → [agent_node] → [tools] → [state_update] → [agent_node] → END
        │
        ├── log_interaction      ← Extract & populate form
        ├── edit_interaction     ← Patch specific fields
        ├── summarize_interaction ← Generate CRM summary
        ├── recommend_followup   ← Strategic follow-ups
        └── search_hcp          ← HCP database lookup
        │
        ▼
  Groq API (gemma2-9b-it)
        │
        ▼
  PostgreSQL Database
```

---

## ⚡ Quick Start

### Prerequisites
- Python 3.11+
- Node.js 20+
- PostgreSQL 14+ (or Docker)
- Groq API Key ([get one free](https://console.groq.com))

### 1. Clone & Environment Setup

```bash
git clone <repo-url>
cd CRM_HCP

# Copy env file and fill in your values
cp .env.example .env
# Edit .env: Add your GROQ_API_KEY
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Start the FastAPI server
uvicorn app.main:app --reload --port 8000
```

Backend runs at: http://localhost:8000
API docs at: http://localhost:8000/docs

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

Frontend runs at: http://localhost:5173

### 4. Database Setup

**Option A: Using Docker (recommended)**
```bash
# From project root
docker-compose up postgres -d

# Tables auto-create on backend startup
```

**Option B: Manual PostgreSQL**
```bash
# Connect to PostgreSQL and run:
psql -U postgres
CREATE DATABASE crm_hcp;
CREATE USER crm_user WITH PASSWORD 'crm_password';
GRANT ALL PRIVILEGES ON DATABASE crm_hcp TO crm_user;
\c crm_hcp
\i schema.sql
```

---

## 🐳 Docker Deployment

```bash
# Run the entire stack with Docker Compose
cp .env.example .env
# Edit .env: Set GROQ_API_KEY

docker-compose up -d

# Services:
# - Frontend:  http://localhost:3000
# - Backend:   http://localhost:8000
# - Postgres:  localhost:5432
```

---

## 🎯 5 LangGraph Tools

| # | Tool | Trigger | Output |
|---|------|---------|--------|
| 1 | `log_interaction` | "I met Dr. Smith..." | Fully populated form JSON |
| 2 | `edit_interaction` | "Change name to Dr. John" | Patch JSON (changed fields only) |
| 3 | `summarize_interaction` | "Generate summary" | Professional CRM paragraph |
| 4 | `recommend_followup` | "What should I do next?" | Prioritized action list |
| 5 | `search_hcp` | "Show Dr. Smith profile" | HCP profile + history |

---

## 🎬 Demo Script (10 minutes)

### Step 1: Log a new interaction (2 min)
Type in the AI chat:
> *"Today I met Dr. Smith at City Hospital. We discussed Product X efficacy and safety data. The sentiment was very positive. I shared clinical study brochures and Product X 10mg samples."*

**Expected**: Form auto-fills with HCP name, date (today), topics, sentiment (positive), materials, and samples.

### Step 2: Edit an interaction (1 min)
Type in the AI chat:
> *"Sorry, the doctor's name should be Dr. Sarah Smith and the sentiment was actually neutral."*

**Expected**: Only `hcp_name` and `sentiment` update. All other fields unchanged.

### Step 3: Generate summary (1.5 min)
Type:
> *"Generate a professional CRM summary of this interaction."*

**Expected**: Professional paragraph describing the meeting.

### Step 4: Get follow-up recommendations (1.5 min)
Type:
> *"What follow-up actions do you recommend?"*

**Expected**: 3-5 prioritized recommendations with timelines.

### Step 5: Search HCP (1 min)
Type:
> *"Show me Dr. Smith's profile and previous interactions."*

**Expected**: HCP profile card with specialty, hospital, and interaction history.

### Step 6: Save to database (1 min)
Click the **Save Interaction** button in the header.

---

## 📁 Project Structure

```
CRM_HCP/
├── backend/
│   ├── app/
│   │   ├── main.py              ← FastAPI entry point
│   │   ├── core/config.py       ← App settings
│   │   ├── database/            ← SQLAlchemy async engine
│   │   ├── models/              ← ORM models (HCP, Interaction, Chat)
│   │   ├── schemas/             ← Pydantic schemas
│   │   ├── tools/               ← 5 LangGraph tools
│   │   │   ├── log_interaction.py
│   │   │   ├── edit_interaction.py
│   │   │   ├── summarize_interaction.py
│   │   │   ├── recommend_followup.py
│   │   │   └── search_hcp.py
│   │   ├── graph/               ← LangGraph agent
│   │   │   ├── state.py         ← InteractionState
│   │   │   └── agent.py         ← StateGraph definition
│   │   ├── prompts/             ← Production prompts
│   │   └── api/                 ← FastAPI routers
│   ├── tests/test_tools.py      ← Unit tests
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── InteractionForm.tsx  ← Left panel (70%)
│   │   │   ├── ChatPanel.tsx        ← Right panel (30%)
│   │   │   ├── ToolExecutionLog.tsx ← Tool event display
│   │   │   ├── Header.tsx
│   │   │   └── TypingIndicator.tsx
│   │   ├── redux/               ← Redux Toolkit store
│   │   │   └── slices/          ← interaction, chat, tool slices
│   │   ├── services/
│   │   │   ├── chatService.ts   ← SSE stream consumer → Redux dispatch
│   │   │   └── api.ts           ← Axios REST client
│   │   ├── types/index.ts       ← TypeScript types
│   │   └── pages/LogInteraction.tsx
│   └── Dockerfile
│
├── schema.sql                   ← PostgreSQL DDL
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## 🧪 Running Tests

```bash
cd backend
pytest tests/ -v --tb=short
```

---

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | ✅ Yes | Your Groq API key |
| `GROQ_MODEL` | No | Default: `gemma2-9b-it` |
| `DATABASE_URL` | No | PostgreSQL async URL |
| `VITE_API_BASE_URL` | No | Backend URL (default: localhost:8000) |

---

## 🏛️ Key Design Decisions

1. **Server-Sent Events (SSE)** for streaming — lightweight, no WebSocket overhead
2. **InjectedState** in LangGraph — tools access graph state without polluting tool signatures
3. **Redux Toolkit** with `updateInteraction` + `patchInteraction` — clean separation between full update and patch
4. **Form is read-only** — enforced at UI level by design (no input elements)
5. **State Update Node** in LangGraph — dedicated node for merging tool output into form_data
6. **Groq gemma2-9b-it** — fast, accurate, supports tool calling

---

## 📊 Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, Redux Toolkit |
| Backend | Python 3.11, FastAPI, Uvicorn |
| AI Framework | LangGraph 0.2, LangChain |
| LLM | Groq API — gemma2-9b-it |
| Database | PostgreSQL 16, SQLAlchemy (async) |
| Streaming | Server-Sent Events (SSE) |
| Fonts | Inter (Google Fonts) |

---

*Built for the AI-First CRM HCP Module assignment.*
