if not ai_enabled or AI_MODE not in {"grok", "groq"} or not XAI_API_KEY:
        reason = (
            f"ai_enabled={ai_enabled} | "
            f"AI_MODE={AI_MODE!r} | "
            f"has_key={bool(XAI_API_KEY)} | "
            f"key_starts_with={XAI_API_KEY[:4]!r}"
        )
        preview = "\n\n".join(
            f"- **{h['source_file']}** (`{h['chunk_id']}`, score `{h['score']}`): {h['text'][:240]}..."
            for h in hits[:2]
        )
        return (
            f"*(Mock Mode — Debug: `{reason}`)*\n\n{preview}",
            hits,
            "mock",
        )
