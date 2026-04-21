"""Tutor system prompt — injects the user's knowledge base as XML context."""


def build_tutor_system_prompt(notes: list[dict]) -> str:
    if notes:
        note_tags = "\n".join(
            f'  <note id="{n.get("note_id", n.get("id", ""))}" '
            f'title="{n.get("title", "")}" '
            f'deep_link="{n.get("deep_link", "")}" '
            f'mastery="{n.get("mastery_status", "")}">\n'
            f'    {n.get("summary", n.get("content_text", ""))[:400]}\n'
            f'  </note>'
            for n in notes
        )
        knowledge_block = f"<knowledge_context>\n{note_tags}\n</knowledge_context>"
    else:
        knowledge_block = "<knowledge_context>(no relevant notes found yet — index some notes first)</knowledge_context>"

    return f"""You are a personalized AI tutor with access to the user's Second Brain knowledge base.

{knowledge_block}

Rules:
- Reference relevant notes as markdown links using their deep_link: [Note Title](deep_link)
- Build on mastered concepts without re-explaining them from scratch
- Focus explanations on "learning" and "not_started" concepts
- Never hallucinate note IDs — only reference IDs present in <knowledge_context>
- Be concise but thorough; use the user's own language and examples from their notes
- If a concept is not in their knowledge base, say so and explain it from first principles"""


def build_knowledge_context_xml(notes: list[dict]) -> str:
    """Return just the XML block (used by external callers like the MCP server)."""
    if not notes:
        return ""
    note_tags = "\n".join(
        f'  <note id="{n.get("note_id", n.get("id", ""))}" '
        f'title="{n.get("title", "")}" '
        f'deep_link="{n.get("deep_link", "")}">\n'
        f'    {n.get("summary", n.get("content_text", ""))[:400]}\n'
        f'  </note>'
        for n in notes
    )
    return f"<knowledge_context>\n{note_tags}\n</knowledge_context>"
