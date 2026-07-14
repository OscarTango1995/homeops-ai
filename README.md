# HomeOps-Ai

A system where you upload pictures, manuals and receipts of your appliances. The AI automatically identifies them, builds an inventory of your home, remembers everything, helps troubleshoot issues, and reminds you when maintenance is due.

## Stack

- **Backend**: FastAPI, SQLAlchemy 2.0, PostgreSQL, Alembic
- **Auth**: JWT (PyJWT), bcrypt password hashing
- **AI**: OpenAI (LLM + vision + embeddings), LangChain, LangGraph, Pinecone (vector search / RAG), Langfuse (LLM observability), Tavily (web search tool), FastAPI `BackgroundTasks` for async document processing
- **Package management**: uv

## Setup

```
copy .env.example .env   # fill in DATABASE_URL secrets and the AI provider keys below
docker-compose up -d     # Postgres + pgAdmin
uv sync
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs` for the interactive Swagger UI. Register a user, log in via the Authorize button, then explore the endpoints below.

### AI provider accounts needed

All have free tiers sufficient for development/demo use:

- **OpenAI** (`OPENAI_API_KEY`) — paid, but the models used here cost fractions of a cent per request at this scale
- **Pinecone** (`PINECONE_API_KEY`) — free Starter tier (index auto-created on first use)
- **Langfuse** (`LANGFUSE_PUBLIC_KEY` / `LANGFUSE_SECRET_KEY`) — free Hobby tier; view traces at your Langfuse dashboard
- **Tavily** (`TAVILY_API_KEY`) — free tier

## Data model

```
User → Home → Room → Appliance → { MaintenanceRecord, Manual }
```

Every resource is scoped to its owning user via a join up this chain — nothing is visible or mutable across users.

## API overview

All routes below are under `/api/v1` and (except auth) require `Authorization: Bearer <token>`.

**Auth**
- `POST /auth/register`, `POST /auth/login`

**CRUD** (standard create/list/get/update/delete, nested under their parent for creation)
- `/homes`, `/homes/{id}/rooms`, `/rooms/{id}/appliances`, `/appliances/{id}/maintenance-records`, `/appliances/{id}/manuals`

**AI features**
- `POST /rooms/{room_id}/appliances/identify` — upload a photo, get a new `Appliance` record auto-populated with name/brand/model/serial number (vision + structured extraction)
- `POST /appliances/{id}/manuals/upload` — upload a manual/receipt/warranty PDF or photo; returns `202` immediately and processes in the background (parses, chunks, embeds into Pinecone for later retrieval, extracts structured facts, backfills empty `purchase_date`/`warranty_expiration_date` on the appliance)
- `GET /manuals/{id}/ingestion-status` — poll the above; returns `pending` → `processing` → `complete`/`failed` plus the extracted facts once done
- `POST /appliances/{id}/maintenance-records/generate-plan` — generates a realistic maintenance schedule for the appliance and creates the `MaintenanceRecord` rows
- `POST /appliances/{id}/diagnose` — describe a symptom; a 3-agent pipeline (Triage → Research → Synthesis, built with LangGraph) classifies urgency, optionally researches the issue using the appliance's own uploaded manuals (RAG via Pinecone) and/or a live web search (Tavily), and returns likely causes, concrete next steps, and urgency

## Known limitations

- No frontend — everything is demoed via Swagger UI
- Document ingestion runs as a FastAPI `BackgroundTask`, not a durable/retriable workflow (Inngest was the original plan; the local Dev Server requires Node.js, which wasn't available in the dev environment — the ingestion logic itself is decoupled from its execution mechanism, so swapping in a real durable executor later doesn't require touching business logic)
- Bulk-creating maintenance records from a generated plan is not atomic (each record commits independently)
- Image-uploaded manuals get structured fact extraction but are not chunked/indexed into Pinecone (only PDFs with a text layer are RAG-searchable)
- No "tool use" for local repair-service-provider lookup (e.g. Yelp/Places) — the diagnosis agent's tools are limited to the appliance's own manuals (RAG) and general web search (Tavily)
