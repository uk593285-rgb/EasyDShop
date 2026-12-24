import os
from pathlib import Path
import streamlit as st

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
INDEX_PATH = DATA_DIR / "brand_index.faiss"
CHUNKS_PATH = DATA_DIR / "brand_chunks.json"
DB_PATH = DATA_DIR / "easydshop.db"


def get_secret(key: str, default: str = "") -> str:
    try:
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:
        pass
    return os.getenv(key, default)


AI_MODE = get_secret("AI_MODE", "mock").strip().lower()
XAI_API_KEY = get_secret("XAI_API_KEY", "").strip()
XAI_MODEL = get_secret("XAI_MODEL", "grok-2-latest").strip()
DEFAULT_RADIUS_KM = float(get_secret("SERVICE_RADIUS_KM", "50.0") or "50.0")
