from typing import Dict, List, Tuple
from openai import OpenAI

from src.config import AI_MODE, XAI_API_KEY, XAI_MODEL
from src.rag import REFUSAL_MESSAGE, STRICT_SYSTEM_PROMPT, retrieve_brand_context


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

    if not ai_enabled or AI_MODE not in {"grok", "groq"} or not XAI_API_KEY:
        preview = "\n\n".join(
            f"- **{h['source_file']}** (`{h['chunk_id']}`, score `{h['score']}`): {h['text'][:240]}..."
            for h in hits[:2]
        )
        return (
            f"*(Mock Mode — no paid API call used)* Based on your approved brand documents:\n\n{preview}",
            hits,
            "mock",
        )

    client = OpenAI(api_key=XAI_API_KEY, base_url="https://api.groq.com/openai/v1")
    resp = client.chat.completions.create(
        model=XAI_MODEL,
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
    return answer or REFUSAL_MESSAGE, hits, "groq"
