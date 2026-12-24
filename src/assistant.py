import os
from typing import Dict, List, Tuple
import streamlit as st
from openai import OpenAI

from src.rag import REFUSAL_MESSAGE, STRICT_SYSTEM_PROMPT, retrieve_brand_context


def _get_api_key() -> str:
    for key_name in ("GROQ_API_KEY", "XAI_API_KEY"):
        try:
            if key_name in st.secrets and str(st.secrets[key_name]).strip():
                return str(st.secrets[key_name]).strip()
        except Exception:
            pass
        env_val = os.getenv(key_name, "").strip()
        if env_val:
            return env_val
    return ""


def ask_brand_assistant(
    question: str,
    ai_enabled: bool = True,
    min_score: float = 0.25,
) -> Tuple[str, List[Dict], str]:
    hits = retrieve_brand_context(question, top_k=4, min_score=min_score)

    if not hits:
        return REFUSAL_MESSAGE, [], "guardrail_no_context"

    context_block = "\n\n---\n\n".join(
        f"[{h['source_file']} | {h['chunk_id']} | {h.get('section_or_page', 'n/a')} | score={h['score']}]\n{h['text']}"
        for h in hits
    )

    api_key = _get_api_key()

    # Only fall back to mock if no API key is found or Admin kill switch is off
    if not ai_enabled or not api_key:
        preview = "\n\n".join(
            f"- **{h['source_file']}** (`{h['chunk_id']}`, score `{h['score']}`): {h['text'][:240]}..."
            for h in hits[:2]
        )
        return (
            f"*(Mock Mode — no API key detected or AI disabled)*\n\n{preview}",
            hits,
            "mock",
        )

    # Auto-route based on key prefix: gsk_ -> Groq, otherwise xAI Grok
    if api_key.startswith("gsk_"):
        base_url = "https://api.groq.com/openai/v1"
        model = "llama-3.3-70b-versatile"
        mode = "groq"
    else:
        base_url = "https://api.x.ai/v1"
        model = "grok-2-latest"
        mode = "grok"

    client = OpenAI(api_key=api_key, base_url=base_url)
    resp = client.chat.completions.create(
        model=model,
        temperature=0.0,
        max_tokens=350,
        messages=[
            {"role": "system", "content": STRICT_SYSTEM_PROMPT},
            {
                "role": "user",
                "content": f"PROVIDED BRAND CONTEXT:\n{context_block}\n\nUSER QUESTION:\n{question}",
            },
        ],
    )
    answer = (resp.choices[0].message.content or "").strip()
    return answer or REFUSAL_MESSAGE, hits, mode
