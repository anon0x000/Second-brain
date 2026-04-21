# Second Brain

> Making information transmission between humans and AI seamless.

---

## The Vision

We consume knowledge constantly — lectures, articles, documentation, research — but most of it disappears. It sits in passive notes, disconnected from each other and invisible to the AI tools we use every day.

**Second Brain** is an open infrastructure for living knowledge. The idea is simple:

- **Analyze** — drop any source of knowledge (PDF, URL, video) and let the AI turn it into a structured, interactive knowledge unit
- **Store** — edit, organize, and own that knowledge in a Notion-style block editor — drag, drop, color, write, make it yours
- **Link** — expose your entire knowledge base to any external AI through MCP, so the AI you talk to actually knows what you know

The result: when you ask an AI a question, it doesn't give you generic internet knowledge. It gives you an answer grounded in *your* notes, citing *your* specific knowledge units with direct links back into your Second Brain.

This is not a note-taking app. It is an infrastructure for human-AI knowledge transmission.

---

## The Three Pillars

### Analyze
Any source of knowledge — a lecture, an article, a paper — goes in raw. What comes out is not a summary. The AI writes **code**: structured, interactive HTML that turns raw information into a rich knowledge experience. Visual hierarchy, color semantics, collapsible sections, importance signals — things that would take a human an hour to design manually, generated in seconds.

This is the same principle behind Google's Disco project: use the LLM's ability to write code, not just text, to produce immersive and high-value artifacts that no plain-text summary could replicate. The output is a living knowledge object — and it is just one example of what an AI skill can produce. The architecture is open: different skills can generate different kinds of knowledge experiences for different types of content.

### Store
The AI is one editor. The human is the other. Every generated knowledge unit lands directly in a Notion-style block editor — drag and drop blocks, rewrite sections, add color, restructure ideas. The human refines what the AI created, adds personal insight, links to other notes. Neither the AI's structure nor the human's edits are lost. The editor saves automatically. The knowledge evolves.

### Link
Each knowledge unit is embedded and indexed. The built-in MCP server exposes your entire Second Brain as a queryable context source. Any MCP-compatible AI — Claude Desktop, or your own — can call `search_brain("query")` and receive the most relevant knowledge units from your personal base. The AI can then reference your specific notes by title, with deep links, in its responses. Information transmission becomes a two-way street.

---

## Iteration 1 — Proof of Concept

This repository is the first iteration. The goal is to prove that the three pillars work together end-to-end:

1. **Analyze** — ingest a PDF or URL → AI generates a structured mastery guide → saved automatically to the editor
2. **Store** — block editor with auto-save, note management, full persistence
3. **Link** — pgvector semantic search, personal AI tutor chat that cites your notes, MCP server for external AI integration

The methodology going forward is a hybrid of agile and structured planning: each iteration ships a working version, collects feedback, and improves — while a longer-term architecture plan guides the direction.

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                    Second Brain                      │
│                                                      │
│  ┌──────────┐   ┌──────────┐   ┌─────────────────┐  │
│  │  Ingest  │   │  Editor  │   │   MCP Server    │  │
│  │ PDF, URL │ → │  Blocks  │ ← │  search_brain   │  │
│  │   LLM    │   │  pgvec   │   │  External AI    │  │
│  └──────────┘   └──────────┘   └─────────────────┘  │
│                                                      │
│  Frontend: Next.js 14 + BlockNote + TypeScript       │
│  Backend:  FastAPI + Python 3.12                     │
│  Database: PostgreSQL + pgvector                     │
│  LLM:      OpenRouter (free) or llama.cpp (offline)  │
└─────────────────────────────────────────────────────┘
```

---

## Stack

| Layer | Technology |
|---|---|
| Frontend | Next.js 14, TypeScript, Tailwind CSS |
| Editor | BlockNote 0.48 — Notion-style block editing |
| Auth | Supabase Auth (JWT) |
| Database | PostgreSQL + pgvector (Supabase or local) |
| Backend | FastAPI, Python 3.12 |
| LLM | OpenRouter (Nemotron 120B / Gemma 4, free tier) or llama.cpp (local) |
| Embeddings | nomic-embed-text via llama.cpp, or gemini-embedding-001 |
| MCP | Python MCP SDK — Claude Desktop integration |
| PDF | PyMuPDF |
| URL | trafilatura |
| Tests | Playwright (e2e) |

---

## Quick Start

### Prerequisites
- Node.js 18+, Python 3.12+
- A Supabase project (free tier) — or local PostgreSQL with pgvector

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

**Backend** — copy `backend/.env.example` → `backend/.env`:
```env
SUPABASE_URL=https://<your-project>.supabase.co
SUPABASE_SERVICE_ROLE_KEY=<service-role-key>
SUPABASE_JWT_SECRET=<jwt-secret>

LLM_PROVIDER=openrouter
OPENROUTER_API_KEY=<key>        # free at openrouter.ai

EMBEDDER_PROVIDER=llamacpp
LLAMACPP_BASE_URL=http://localhost:8080
LLAMACPP_EMBED_URL=http://localhost:8081

INTERNAL_API_KEY=<random-secret>
FRONTEND_URL=http://localhost:3000
```

### 3. Database migrations

Run in order in your Supabase SQL editor:
```
supabase/migrations/001_initial_schema.sql
supabase/migrations/002_rls_policies.sql
supabase/migrations/003_fix_handle_new_user.sql
supabase/migrations/004_vector_index.sql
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
npm install && npm run dev
```

Open [http://localhost:3000](http://localhost:3000)

---

## Running Fully Offline (llama.cpp)

No API keys. No data leaving your machine.

```bash
# Build llama.cpp
git clone https://github.com/ggml-org/llama.cpp
cd llama.cpp && cmake -B build && cmake --build build --config Release -j4

# Download models into llama.cpp/models/
# Generation: google_gemma-4-e2b-it-Q4_K_M.gguf (~1.2 GB)
#   https://huggingface.co/bartowski/google_gemma-4-e2b-it-GGUF
# Embeddings: nomic-embed-text-v1.5.f16.gguf (~270 MB)
#   https://huggingface.co/nomic-ai/nomic-embed-text-v1.5-GGUF

# Start generation server
./build/bin/llama-server -m models/google_gemma-4-e2b-it-Q4_K_M.gguf --port 8080 --ctx-size 8192 -ngl 0

# Start embedding server
./build/bin/llama-server -m models/nomic-embed-text-v1.5.f16.gguf --port 8081 --embedding --ctx-size 2048 -ngl 0

# Switch in backend/.env
# LLM_PROVIDER=llamacpp
# EMBEDDER_PROVIDER=llamacpp
```

Runs in ~2.7 GB RAM with the E2B model.

---

## MCP — Connecting Your Brain to External AI

```json
{
  "mcpServers": {
    "second-brain": {
      "command": "/path/to/second_brain/backend/.venv/bin/python",
      "args": ["/path/to/second_brain/backend/mcp_server.py"],
      "env": {
        "FASTAPI_URL": "http://localhost:8000",
        "INTERNAL_API_KEY": "<your-internal-key>",
        "SECOND_BRAIN_USER_ID": "<your-supabase-user-uuid>"
      }
    }
  }
}
```

Available tools: `search_brain(query)`, `get_note(note_id)`, `list_notes()`

---

## LLM Providers

| `LLM_PROVIDER` | Model | Notes |
|---|---|---|
| `openrouter` | Nemotron 120B / Gemma 4 26B | Default — free, no billing needed |
| `llamacpp` | Gemma 4 E2B / E4B (local) | Fully offline — ~2–3 GB RAM |
| `gemini` | gemini-2.0-flash | Requires Google AI billing |

---

## Running Tests

```bash
cp frontend/.env.test.example frontend/.env.test
# fill in TEST_EMAIL and TEST_PASSWORD

cd frontend && npx playwright test
```

---

## Roadmap

This is iteration 1. The three pillars are proven. What comes next:

- [ ] Video and audio ingestion — yt-dlp + Whisper transcription
- [ ] Knowledge graph — visual map of notes and their connections
- [ ] Mastery tracking — per-section learning status and dashboard
- [ ] Full-text search across the knowledge base
- [ ] Export to Markdown, HTML, PDF
- [ ] Fully local stack — replace Supabase with local PostgreSQL + Docker
- [ ] Mobile-responsive UI
- [ ] Collaborative Second Brain — shared knowledge bases

---

## Contributing

The project follows a hybrid agile/waterfall approach: structured iteration plans with room for feedback and course correction at every delivery.

If you want to contribute:
1. Open an issue describing what you want to build or fix
2. Fork, branch, and submit a pull request
3. Feedback and iteration happen openly

All contributions welcome — features, bug fixes, docs, ideas.

---

## License

MIT
