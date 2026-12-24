import json, os
from pathlib import Path
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
INDEX = Path(__file__).resolve().parent.parent / "rag_index"

class Retriever:
    def __init__(self, folder=INDEX):
        self.chunks, self.emb, self.model, self.vec = [], None, None, None
        f = Path(folder)/"chunks.json"
        if not f.exists():
            return
        data = json.loads(f.read_text(encoding="utf-8"))
        for c in data.get("chunks", []) if isinstance(data, dict) else data:
            m = {**c, **c.get("metadata", {})}
            self.chunks.append({"text": m.get("text") or m.get("content") or m.get("chunk", ""),
                "source": Path(str(m.get("source") or m.get("filename") or m.get("file", "unknown"))).name,
                "page": m.get("page") or m.get("page_number") or "?"})
        if not self.chunks:
            return
        e, name = Path(folder)/"embeddings.npy", os.getenv("EMBED_MODEL")
        if e.exists() and name:  # must be the model that built the index
            emb = np.load(e)
            if len(emb) == len(self.chunks):
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer(name)
                self.emb = emb/np.linalg.norm(emb, axis=1, keepdims=True)
        self.vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3,5))
        self.mat = self.vec.fit_transform([c["source"].replace("_"," ")+" "+c["text"] for c in self.chunks])

    def search(self, query, k=3):
        if not self.chunks:
            return []
        if self.model is not None:
            q = self.model.encode([query], normalize_embeddings=True)[0]
            s, floor = self.emb @ q, .25
        else:
            s, floor = (self.mat @ self.vec.transform([query]).T).toarray().ravel(), .08
        return [{**self.chunks[i], "score": float(s[i])} for i in np.argsort(-s)[:k] if s[i] >= floor]
