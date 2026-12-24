# EasyDShop V4 (prototype)
## Local
    pip install -r requirements.txt
    cp .streamlit/secrets.toml.example .streamlit/secrets.toml   # set ADMIN_PASSWORD
    streamlit run app.py
## RAG index
Keep your existing `rag_index/` files. Set `EMBED_MODEL` to the exact model used in Colab to use `embeddings.npy`; otherwise keyword search over `chunks.json` is used.
To rebuild (locally or in Colab): put the 6 PDFs in `pdfs/`, run `python scripts/build_rag_index.py`.
## Config
`DATABASE_URL` switches to PostgreSQL (tables are created on first run). Grok needs `AI_MODE="grok"`, `XAI_API_KEY`, `XAI_MODEL`.
## Deploy
1. Add `assets/logo.*`, `assets/styles.css`, and `rag_index/` files.
2. Push to GitHub; confirm `.env` and `secrets.toml` are not committed.
3. On Streamlit Community Cloud, connect the repo, main file `app.py`.
4. App Settings → Secrets: `AI_MODE="mock"`, `ADMIN_PASSWORD="..."`.
5. Run `pytest`; check all 5 pages and cited answers.
6. SQLite on Streamlit Cloud is ephemeral (demo only); use hosted PostgreSQL beyond the prototype.
