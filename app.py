import os
from pathlib import Path
import streamlit as st
logo = next((str(p) for p in (Path("assets/logo.png"), Path("assets/logo.svg")) if p.exists()), None)
st.set_page_config(page_title="EasyDShop", page_icon=logo or "🛒", layout="wide")
try:
    for k, v in st.secrets.items():
        if isinstance(v, str): os.environ.setdefault(k, v)
except Exception:
    pass  # no secrets file
from db.connection import backend
css = Path("assets/styles.css")
if css.exists(): st.html(f"<style>{css.read_text(encoding='utf-8')}</style>")
if logo: st.logo(logo)
st.sidebar.caption(f"AI: {os.getenv('AI_MODE','mock')} · DB: {backend()}")
st.warning("Demo store coordinates: owner confirmation required.")
st.navigation([st.Page(f"pages/{f}.py", title=t) for f, t in [("1_Shop","Shop"),("2_Checkout_Geofence","Checkout"),
    ("3_AI_Assistant","AI Assistant"),("4_Admin_Ops","Admin Ops"),("5_Ration_Calculator","Ration Calculator")]]).run()
