from pathlib import Path
import json
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

class BlueprintRAG:
    def __init__(self, index_dir: str | Path = "rag_index"):
        index_dir = Path(index_dir)
        self.meta = json.loads((index_dir / "meta.json").read_text(encoding="utf-8"))
        self.chunks = json.loads((index_dir / "chunks.json").read_text(encoding="utf-8"))
        self.embeddings = np.load(index_dir / "embeddings.npy")
        self.embedder = SentenceTransformer(self.meta["model_name"])

    def retrieve(self, query: str, top_k: int = 4) -> list[dict]:
        q_emb = self.embedder.encode([query], normalize_embeddings=True).astype(np.float32)
        scores = cosine_similarity(q_emb, self.embeddings)[0]
        top_idx = np.argsort(scores)[::-1][:top_k]
        return [{**self.chunks[i], "score": float(scores[i])} for i in top_idx]
