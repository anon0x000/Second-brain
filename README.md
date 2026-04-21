# Second Brain

An AI-powered personal knowledge OS. Drop a PDF or paste any URL — the AI reads it and generates a structured mastery guide directly in your Notion-style block editor. Later, ask your personal AI tutor a question and it answers using your own notes as context.

---

## The core loop

```
Ingest → Learn → Ask → Connect
```

1. **Ingest** — Drop a PDF or paste a URL. The AI extracts the content and generates a two-layer structured study guide: a scannable overview callout (2-min read) and expandable deep-dive sections, saved automatically to your block editor.

2. **Learn** — Browse and edit your notes in a Notion-style block editor with auto-save. Every note is AI-organized with importance levels, color-coded callouts, and nested detail sections.

3. **Ask** — Chat with your personal AI tutor. It does semantic search over your entire knowledge base, retrieves the most relevant notes, and answers in the context of what *you* already know — citing your own notes with deep links.

4. **Connect** — The built-in MCP server lets Claude Desktop (or any MCP-compatible AI client) call `search_brain("query")` and get back relevant notes from your Second Brain.

---

## Features

- **Notion-style block editor** — BlockNote with 2s auto-save, title editing, and full persistence
- **AI ingestion pipeline** — PDF upload + URL paste → structured mastery guide with sections, callouts, and toggles
- **Semantic search** — pgvector embeddings for intelligent retrieval across your entire note library
- **Personal AI tutor** — context-aware chat that references your notes by title with deep links
- **MCP server** — expose `search_brain`, `get_note`, and `list_notes` to any MCP-compatible AI
- **Dual-mode LLM** — OpenRouter free tier (no billing required) or llama.cpp for fully offline inference
- **Privacy-first** — can run 100% locally: llama.cpp + local PostgreSQL, zero cloud dependency
- **Supabase Auth** — email/password authentication with JWT, protected routes, RLS on all tables

---

## Architecture

```
frontend/   Next.js 14 (App Router, TypeScript, Tailwind CSS)
backend/    FastAPI + Python 3.12
database/   PostgreSQL + pgvector (Supabase hosted or local Docker)
editor/     BlockNote 0.48
llm/        OpenRouter (free tier) or llama.cpp (local, offline)
embeddings/ nomic-embed-text via llama.cpp, or gemini-embedding-001
mcp/        MCP server — Claude Desktop integration
```

## Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Editor | BlockNote 0.48 (`@blocknote/mantine`) |
| Auth | Supabase Auth (JWT) |
| Database | Supabase PostgreSQL + pgvector |
| Backend | FastAPI, Uvicorn, Python 3.12 |
| LLM | OpenRouter (Nemotron 120B / Gemma 4, free) or llama.cpp (local) |
| Embeddings | nomic-embed-text via llama.cpp or `gemini-embedding-001` |
| PDF extraction | PyMuPDF |
| URL extraction | trafilatura |
| MCP | `mcp` Python SDK |
| Tests | Playwright (e2e) |

---

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.12+
- A Supabase project (free tier works) — or local PostgreSQL with pgvector

### 1. Clone

```bash
git clone https://github.com/anon0x000/Second-brain.git
cd Second-brain
```

### 2. Configure

**Frontend** — create `frontend/.env.local`:

```env
NEXT_PUBLIC_SUPABASE_URL=https://<your-project>.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=<anon-key>
FASTAPI_URL=http://localhost:8000
```

**Backend** — copy `backend/.env.example` to `backend/.env` and fill in:

```env
SUPABASE_URL=https://<your-project>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<service-role-key>
SUPABASE_JWT_SECRET=<jwt-secret>

LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=<openrouter-key>   # free at openrouter.ai

EMBEDDER_PROVIDER=llamacpp            # or "gemini" if you have billing
LLAMACPP_BASE_URL=http://localhost:8080
LLAMACPP_EMBED_URL=http://localhost:8081

INTERNAL_API_KEY=<random-secret>      # shared between FastAPI and MCP server
FRONTEND_URL=http://localhost:3000
```

### 3. Run database migrations

Run these in order in your Supabase SQL editor (Dashboard → SQL Editor):

```
supabase/migrations/001_initial_schema.sql
supabase/migrations/002_rls_policies.sql
supabase/migrations/003_fix_handle_new_user.sql
supabase/migrations/004_vector_index.sql   ← pgvector, needed for chat/retrieval
```

### 4. Start

```bash
# Terminal 1 — Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --port 8000 --reload

# Terminal 2 — Frontend
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

---

## LLM Providers

Controlled by `LLM_PROVIDER` in `backend/.env` — no code changes needed to switch.

| `LLM_PROVIDER` | Model | Notes |
|---|---|---|
| `openrouter` | Nemotron 120B (primary) / Gemma 4 26B (fallback) | Default — free, no billing required |
| `llamacpp` | Gemma 4 E2B or E4B (quantized, local) | Fully offline, ~2–3 GB RAM |
| `gemini` | `gemini-2.0-flash` | Requires Google AI billing |

| `EMBEDDER_PROVIDER` | Model | Notes |
|---|---|---|
| `llamacpp` | nomic-embed-text (768-dim) | Default — free, offline |
| `gemini` | `gemini-embedding-001` (768-dim) | Requires Google AI billing |

---

## Running Locally with llama.cpp

Run the AI entirely offline — no API keys, no rate limits, no data leaving your machine.

```bash
# 1. Build llama.cpp
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp && cmake -B build && cmake --build build --config Release -j4

# 2. Download models (place in llama.cpp/models/)
#    Generation: google_gemma-4-e2b-it-Q4_K_M.gguf (~1.2 GB)
#    From: https://huggingface.co/bartowski/google_gemma-4-e2b-it-GGUF
#
#    Embeddings: nomic-embed-text-v1.5.f16.gguf (~270 MB)
#    From: https://huggingface.co/nomic-ai/nomic-embed-text-v1.5-GGUF

# 3. Start generation server (Terminal 3)
./build/bin/llama-server \
  -m models/google_gemma-4-e2b-it-Q4_K_M.gguf \
  --port 8080 --ctx-size 8192 -ngl 0

# 4. Start embedding server (Terminal 4)
./build/bin/llama-server \
  -m models/nomic-embed-text-v1.5.f16.gguf \
  --port 8081 --embedding --ctx-size 2048 -ngl 0

# 5. Switch providers in backend/.env
#    LLM_PROVIDER=llamacpp
#    EMBEDDER_PROVIDER=llamacpp
```

Hardware: the E2B model runs in ~2.7 GB RAM total (model + app). The E4B model uses ~4.1 GB.

---

## MCP Server (Claude Desktop)

Connect your Second Brain to Claude Desktop so it can search your notes with `search_brain("query")`.

```bash
# Install the MCP dependency
cd backend && pip install mcp
```

Add to your Claude Desktop config (`~/.config/claude/claude_desktop_config.json` on Linux, `~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

```json
{
  "mcpServers": {
    "second-brain": {
      "command": "/path/to/second_brain/backend/.venv/bin/python",
      "args": ["/path/to/second_brain/backend/mcp_server.py"],
      "env": {
        "FASTAPI_URL": "http://localhost:8000",
        "INTERNAL_API_KEY": "<your-internal-key-from-.env>",
        "SECOND_BRAIN_USER_ID": "<your-supabase-user-uuid>"
      }
    }
  }
}
```

Available tools: `search_brain(query)`, `get_note(note_id)`, `list_notes()`.

---

## Running Tests

```bash
# Set test credentials
cp frontend/.env.test.example frontend/.env.test
# edit frontend/.env.test with your TEST_EMAIL and TEST_PASSWORD

cd frontend

# All tests (requires both servers running)
npx playwright test

# Auth guards only (no login required)
npx playwright test --project=protected-routes

# Note CRUD (requires auth)
npx playwright test --project=notes-crud

# PDF ingest — place a PDF at frontend/e2e/fixtures/test.pdf first
npx playwright test --project=ingest --grep "PDF"
```

---

## Mastery Guide Format

The LLM generates structured HTML following a two-layer system:

- **Overview callout** (blue) — scannable in 2 min: What / How / Why / Takeaway
- **Deep Dive toggles** (`<details>`) — sub-concepts, definitions, code examples, tables
- `data-importance` on every section (0–6 scale, maps to background color)
- Callout color semantics: red = critical, orange = warning, purple = insight, blue = overview
- Hidden metadata block used by the indexer to extract topics and summary for semantic search

See `backend/prompts/mastery_guide.py` for the full prompt.

---

## Roadmap

- [ ] Video/audio ingestion — yt-dlp + faster-whisper transcription
- [ ] Knowledge graph — D3.js force-directed view of note connections
- [ ] Mastery tracking — per-section status, aggregate dashboard
- [ ] Full-text search — PostgreSQL tsvector + GIN index
- [ ] Export — Markdown, HTML, PDF
- [ ] Local PostgreSQL mode — full offline stack with Docker (no Supabase required)

---

## Contributing

Contributions are welcome. Please open an issue first to discuss any large changes.

1. Fork the repo
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes
4. Open a pull request

---

## License

MIT
