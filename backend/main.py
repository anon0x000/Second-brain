from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from core.config import settings
from routers import notes, ingest, retrieval, chat, internal

app = FastAPI(title="Second Brain API", version="0.2.0", redirect_slashes=False)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(notes.router)
app.include_router(ingest.router)
app.include_router(retrieval.router)
app.include_router(chat.router)
app.include_router(internal.router)


@app.get("/health")
async def health():
    return {"status": "ok"}
