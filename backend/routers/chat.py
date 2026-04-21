"""Chat router — context-augmented streaming chat using the user's Second Brain."""

import json
import httpx
from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from routers.ingest import get_user_id
from services.embedder import embed
from services.retriever import retrieve
from prompts.tutor import build_tutor_system_prompt
from core.config import settings

router = APIRouter(prefix="/chat", tags=["chat"])

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_MODEL = "nvidia/nemotron-3-super-120b-a12b:free"


class Message(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: list[Message]
    query: str  # latest user message text, used for semantic retrieval


@router.post("")
async def chat(body: ChatRequest, authorization: str = Header()):
    user_id = get_user_id(authorization)

    # Retrieve relevant notes (graceful: chat still works if retrieval fails)
    notes: list[dict] = []
    try:
        query_embedding = embed(body.query)
        notes = retrieve(query_embedding, user_id)
    except Exception:
        pass

    system_prompt = build_tutor_system_prompt(notes)

    messages_payload = [{"role": "system", "content": system_prompt}]
    messages_payload += [{"role": m.role, "content": m.content} for m in body.messages]

    async def generate():
        yield f"data: {json.dumps({'type': 'context', 'notes': notes})}\n\n"

        if settings.llm_provider == "llamacpp":
            url = f"{settings.llamacpp_base_url}/v1/chat/completions"
            headers = {"Content-Type": "application/json"}
            payload = {
                "model": settings.llamacpp_model,
                "messages": messages_payload,
                "max_tokens": 2048,
                "stream": True,
            }
        else:
            if not settings.openrouter_api_key:
                yield f"data: {json.dumps({'type': 'error', 'content': 'OPENROUTER_API_KEY not set'})}\n\n"
                yield "data: [DONE]\n\n"
                return
            url = OPENROUTER_URL
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {settings.openrouter_api_key}",
            }
            payload = {
                "model": OPENROUTER_MODEL,
                "messages": messages_payload,
                "max_tokens": 2048,
                "stream": True,
            }

        try:
            async with httpx.AsyncClient(timeout=240) as client:
                async with client.stream("POST", url, headers=headers, json=payload) as resp:
                    if resp.status_code != 200:
                        body_text = await resp.aread()
                        yield f"data: {json.dumps({'type': 'error', 'content': f'LLM error {resp.status_code}: {body_text.decode()}'})}\n\n"
                        yield "data: [DONE]\n\n"
                        return
                    async for line in resp.aiter_lines():
                        if line.startswith("data: ") and line != "data: [DONE]":
                            try:
                                data = json.loads(line[6:])
                                delta = data["choices"][0]["delta"].get("content", "")
                                if delta:
                                    yield f"data: {json.dumps({'type': 'text', 'content': delta})}\n\n"
                            except Exception:
                                pass
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'content': str(e)})}\n\n"

        yield "data: [DONE]\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
