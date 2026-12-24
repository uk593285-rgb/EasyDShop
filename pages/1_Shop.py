from datetime import date, timedelta
import streamlit as st
from core.search import search
from db.connection import q
st.title("Shop")
cart = st.session_state.setdefault("cart", {})
today = date.today()
items = search(st.text_input("Search (English / اردو / Roman Urdu / SKU)"), q("SELECT * FROM products ORDER BY name"))
if not items: st.info("No matching items.")
for p in items:
    a, b, c = st.columns([4,2,1])
    exp = p["expiry"] < today.isoformat()
    near = p["expiry"] <= (today+timedelta(30)).isoformat()
    a.write(f"**{p['name']}** · {p['name_ur']}  \n{p['sku']} · Rs {p['price']:.0f}")
    b.write("🔴 Expired" if exp else "Out of stock" if not p["stock"] else f"🟠 Near expiry · {p['stock']}" if near else f"🟢 {p['stock']} in stock")
    if c.button("Add", key=p["sku"], disabled=exp or cart.get(p["id"],0) >= p["stock"]):
        cart[p["id"]] = cart.get(p["id"],0)+1
        st.toast("Added")
st.sidebar.write(f"Cart items: {sum(cart.values())}")
