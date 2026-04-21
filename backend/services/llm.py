"""LLM client — OpenRouter, llama.cpp, or Gemini, switched via LLM_PROVIDER env var."""

import json
import re
from fastapi import HTTPException
from prompts.mastery_guide import build_mastery_guide_prompt
from core.config import settings

OPENROUTER_DEFAULT_MODEL = "nvidia/nemotron-3-super-120b-a12b:free"


# ── OpenRouter (OpenAI-compatible) ─────────────────────────────────────────

_openrouter_client = None


def _get_openrouter():
    global _openrouter_client
    if _openrouter_client is None:
        from openai import OpenAI
        if not settings.openrouter_api_key:
            raise RuntimeError("OPENROUTER_API_KEY is not set in backend/.env")
        _openrouter_client = OpenAI(
            base_url="https://openrouter.ai/api/v1",
            api_key=settings.openrouter_api_key,
        )
    return _openrouter_client


def _openrouter_complete(system: str, user: str, model: str | None = None) -> str:
    client = _get_openrouter()
    try:
        stream = client.chat.completions.create(
            model=model or OPENROUTER_DEFAULT_MODEL,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            max_tokens=8192,
            stream=True,
            timeout=240,
        )
        chunks = []
        for chunk in stream:
            if chunk.choices and chunk.choices[0].delta.content:
                chunks.append(chunk.choices[0].delta.content)
        content = "".join(chunks)
    except Exception as e:
        msg = str(e)
        if "429" in msg or "quota" in msg.lower() or "rate" in msg.lower():
            raise HTTPException(status_code=503, detail=f"OpenRouter rate limit: {msg}")
        raise HTTPException(status_code=502, detail=f"OpenRouter error: {msg}")

    if not content:
        raise HTTPException(status_code=502, detail="OpenRouter returned empty content.")
    return content


# ── llama.cpp (OpenAI-compatible local server) ─────────────────────────────

def _llamacpp_complete(system: str, user: str, max_tokens: int = 2000) -> str:
    import httpx
    payload = {
        "model": settings.llamacpp_model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "max_tokens": max_tokens,
        "stream": True,
    }
    chunks = []
    try:
        with httpx.Client(timeout=httpx.Timeout(connect=10, read=1800, write=30, pool=10)) as client:
            with client.stream(
                "POST",
                f"{settings.llamacpp_base_url}/v1/chat/completions",
                json=payload,
            ) as resp:
                if resp.status_code != 200:
                    error = resp.read().decode()
                    raise RuntimeError(f"HTTP {resp.status_code}: {error[:300]}")
                for line in resp.iter_lines():
                    if line.startswith("data: ") and line != "data: [DONE]":
                        try:
                            data = json.loads(line[6:])
                            delta = data["choices"][0]["delta"].get("content", "")
                            if delta:
                                chunks.append(delta)
                        except Exception:
                            pass
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"llama.cpp error: {e}")
    content = "".join(chunks)
    if not content:
        raise HTTPException(status_code=502, detail="llama.cpp returned empty content.")
    return content


# ── Gemini ─────────────────────────────────────────────────────────────────

_gemini_client = None


def _get_gemini():
    global _gemini_client
    if _gemini_client is None:
        from google import genai
        if not settings.google_api_key:
            raise RuntimeError("GOOGLE_API_KEY is not set in backend/.env")
        _gemini_client = genai.Client(api_key=settings.google_api_key)
    return _gemini_client


def _gemini_complete(prompt: str) -> str:
    from google.genai import errors as genai_errors
    client = _get_gemini()
    try:
        response = client.models.generate_content(
            model="gemini-2.0-flash",
            contents=prompt,
        )
        return response.text
    except genai_errors.ClientError as e:
        if e.status_code == 429:
            raise HTTPException(
                status_code=503,
                detail="Gemini quota exhausted. Enable billing or switch LLM_PROVIDER.",
            )
        raise HTTPException(status_code=502, detail=f"Gemini API error: {e}")


# ── Public API ──────────────────────────────────────────────────────────────

def generate_mastery_guide(source_text: str, title: str = "", model_override: str | None = None) -> str:
    system = "Follow the instructions in the user message exactly. Output only HTML."

    if model_override == "llamacpp" or settings.llm_provider == "llamacpp":
        # 4096 ctx − ~1000 tokens template − 600 output = fits comfortably
        # 600 tokens ≈ 3 min on CPU-only — acceptable for local/offline demo
        prompt = build_mastery_guide_prompt(source_text[:3000], title)
        return _llamacpp_complete(system, prompt, max_tokens=600)
    if settings.llm_provider == "gemini":
        prompt = build_mastery_guide_prompt(source_text, title)
        return _gemini_complete(prompt)
    prompt = build_mastery_guide_prompt(source_text, title)
    return _openrouter_complete(system, prompt, model=model_override)


def extract_metadata(source_text: str, model_override: str | None = None) -> dict:
    user_prompt = (
        f"Extract the main title and up to 5 topic keywords from the text below.\n"
        f"Return ONLY valid JSON: {{\"title\": \"...\", \"topics\": [\"...\", \"...\"]}}\n\n"
        f"TEXT:\n{source_text[:1500]}"
    )
    system = "You extract metadata. Return only valid JSON, no commentary."

    if model_override == "llamacpp" or settings.llm_provider == "llamacpp":
        text = _llamacpp_complete(system, user_prompt, max_tokens=200)
    elif settings.llm_provider == "gemini":
        text = _gemini_complete(user_prompt)
    else:
        text = _openrouter_complete(system, user_prompt)

    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.MULTILINE).strip()
    return json.loads(text)
