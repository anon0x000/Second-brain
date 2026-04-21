"""Embedding service — llama.cpp (default) or Gemini, switched via EMBEDDER_PROVIDER."""

from core.config import settings

EMBEDDING_DIM = 768


def embed(text: str) -> list[float]:
    """Return a 768-dim embedding vector for the given text."""
    if settings.embedder_provider == "gemini":
        return _embed_gemini(text)
    return _embed_llamacpp(text)


# ── llama.cpp embedding server ──────────────────────────────────────────────

def _embed_llamacpp(text: str) -> list[float]:
    import httpx
    try:
        resp = httpx.post(
            f"{settings.llamacpp_embed_url}/v1/embeddings",
            json={"model": "nomic-embed-text", "input": text[:1500]},
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["data"][0]["embedding"]
    except Exception as e:
        raise RuntimeError(
            f"llama.cpp embedding server unreachable at {settings.llamacpp_embed_url}. "
            f"Start it with: ./llama-server -m nomic-embed-text-v1.5.f16.gguf --port 8081 --embedding. "
            f"Error: {e}"
        )


# ── Gemini embeddings (fallback, requires billing) ──────────────────────────

_gemini_client = None


def _embed_gemini(text: str) -> list[float]:
    global _gemini_client
    from google import genai
    from google.genai import types as genai_types
    if _gemini_client is None:
        if not settings.google_api_key:
            raise RuntimeError("GOOGLE_API_KEY is not set — needed for Gemini embeddings")
        _gemini_client = genai.Client(api_key=settings.google_api_key)
    result = _gemini_client.models.embed_content(
        model="models/gemini-embedding-001",
        contents=text[:8000],
        config=genai_types.EmbedContentConfig(output_dimensionality=EMBEDDING_DIM),
    )
    return list(result.embeddings[0].values)
