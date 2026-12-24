import pandas as pd
import streamlit as st

from src.assistant import ask_brand_assistant
from src.config import AI_MODE
from src.db import get_store_settings, init_db, list_products, update_store_settings
from src.geofence import check_geofence
from src.search import search_products

st.set_page_config(page_title="EasyDShop V4 — Mansehra Pilot", layout="wide")
init_db()

if "cart" not in st.session_state:
    st.session_state.cart = {}

st.title("EasyDShop V4 — Mansehra Smart Grocery Prototype")
st.caption("Single owner-operated store · 50 km configurable geofence · Brand-only RAG + Grok mock fallback")

tabs = st.tabs([
    "Storefront & Search",
    "Delivery Geofence Check",
    "Monthly Ration Calculator",
    "Brand Assistant (RAG)",
    "Admin Settings",
])

settings = get_store_settings()
products = list_products()

with tabs[0]:
    q = st.text_input("Search groceries (English, Urdu, or Roman Urdu)", placeholder="e.g., aloo, آلو, pyaz, daal, EDS-001")
    results = search_products(q, products)
    st.write(f"Showing **{len(results)}** items")

    cols = st.columns(2)
    for idx, p in enumerate(results):
        with cols[idx % 2]:
            with st.container(border=True):
                st.subheader(f"{p['name']} (`{p['sku']}`)")
                st.write(f"Category: {p['category']} · **Rs. {p['price_pkr']:.0f}** · Stock: {p['stock_qty']}")
                if st.button("Add to Cart", key=f"add_{p['sku']}"):
                    st.session_state.cart[p["sku"]] = st.session_state.cart.get(p["sku"], 0) + 1
                    st.success(f"Added {p['name']} to cart")

    if st.session_state.cart:
        st.divider()
        st.subheader("Cart Summary (Estimate)")
        total = 0.0
        for sku, qty in st.session_state.cart.items():
            prod = next((x for x in products if x["sku"] == sku), None)
            if prod:
                line = prod["price_pkr"] * qty
                total += line
                st.write(f"- {prod['name']} × {qty} = Rs. {line:.0f}")
        st.write(f"**Estimated Subtotal:** Rs. {total:.0f}")
        if st.button("Clear Cart"):
            st.session_state.cart = {}
            st.rerun()

with tabs[1]:
    st.write(
        "Check straight-line Haversine distance from the owner-confirmed store entrance coordinates. "
        "Road ETA and rider capacity must be confirmed separately."
    )
    c1, c2 = st.columns(2)
    cust_lat = c1.number_input("Customer Latitude", value=34.3302, format="%.6f")
    cust_lon = c2.number_input("Customer Longitude", value=73.1968, format="%.6f")

    if st.button("Check Eligibility"):
        ok, dist, msg = check_geofence(
            settings["store_lat"],
            settings["store_lon"],
            cust_lat,
            cust_lon,
            settings["radius_km"],
        )
        if ok:
            st.success(msg)
        else:
            st.warning(msg)

with tabs[2]:
    st.write("Indicative monthly grocery estimate using current catalogue prices.")
    household = st.slider("Household Size (members)", 1, 12, 4)
    budget = st.number_input("Target Monthly Budget (PKR, optional)", min_value=0, value=0, step=500)

    rows = []
    total_est = 0.0
    for p in products:
        qty = max(1, round(household * 0.5))
        line_cost = qty * p["price_pkr"]
        total_est += line_cost
        rows.append({"SKU": p["sku"], "Item": p["name"], "Est. Qty": qty, "Unit PKR": p["price_pkr"], "Total PKR": line_cost})

    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
    st.metric("Indicative Monthly Total", f"Rs. {total_est:,.0f}")
    if budget > 0 and total_est > budget:
        st.warning(f"Over target budget by Rs. {total_est - budget:,.0f}. Consider smaller pack sizes or substitutions.")

with tabs[3]:
    st.write(f"Active AI mode: **`{AI_MODE}`** · Strictly grounded in `brand_index.faiss` + `brand_chunks.json`.")
    user_q = st.text_input("Ask a question about EasyDShop brand docs")
    min_score = st.slider("Minimum cosine similarity threshold", 0.10, 0.70, 0.25, 0.05)

    if st.button("Ask Assistant") and user_q.strip():
        answer, hits, used_mode = ask_brand_assistant(
            user_q.strip(),
            ai_enabled=bool(settings["ai_enabled"]),
            min_score=min_score,
        )
        st.markdown(f"**Response** (`{used_mode}`):")
        st.info(answer)
        if hits:
            with st.expander("Retrieved Brand Chunks"):
                for h in hits:
                    st.markdown(f"**{h['source_file']}** | `{h['chunk_id']}` | score `{h['score']}`")
                    st.caption(h["text"])

with tabs[4]:
    st.subheader("Store Centre & AI Kill Switch")
    s_lat = st.text_input("STORE_LAT (leave blank until owner-confirmed)", value="" if settings["store_lat"] is None else str(settings["store_lat"]))
    s_lon = st.text_input("STORE_LON (leave blank until owner-confirmed)", value="" if settings["store_lon"] is None else str(settings["store_lon"]))
    radius = st.number_input("SERVICE_RADIUS_KM", min_value=1.0, max_value=200.0, value=float(settings["radius_km"]), step=1.0)
    ai_on = st.checkbox("Enable AI Assistant (uncheck to activate kill switch)", value=bool(settings["ai_enabled"]))

    if st.button("Save Admin Settings"):
        lat_val = float(s_lat) if s_lat.strip() else None
        lon_val = float(s_lon) if s_lon.strip() else None
        update_store_settings(lat_val, lon_val, radius, ai_on)
        st.success("Settings saved.")
