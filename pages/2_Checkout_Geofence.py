import streamlit as st
from core import geofence as g
from db.connection import q, run, now, place_order
st.title("Checkout")
cart = st.session_state.setdefault("cart", {})
prods = {p["id"]:p for p in q("SELECT * FROM products")}
for i, n in cart.items(): st.write(f"{prods[i]['name']} × {n} = Rs {prods[i]['price']*n:.0f}")
if cart and st.button("Clear cart"):
    cart.clear(); st.rerun()
PINS = {"Mansehra City":(34.330,73.197),"Shinkiari":(34.473,73.270),"Near boundary":(34.771,73.197),"Islamabad (outside)":(33.684,73.048),"Custom":(34.33,73.197)}
pin = st.selectbox("Delivery pin", PINS)
lat = st.number_input("Latitude", value=PINS[pin][0], format="%.4f", key="la"+pin)
lon = st.number_input("Longitude", value=PINS[pin][1], format="%.4f", key="lo"+pin)
status, d = g.check(lat, lon)
zone = g.active_zone(lat, lon, q("SELECT * FROM zones"))
(st.error if status=="outside" else st.warning if status=="near_boundary" else st.success)(f"{status.replace('_',' ').title()} · {d} km straight-line")
st.caption(f"Zone: {zone or 'no active zone, store must confirm'} · {g.ETA_FALLBACK}")
ok = status != "outside"
reason = ""
if not ok and st.session_state.get("admin"):
    reason = st.text_input("Admin override reason")
    ok = bool(reason.strip())
name = st.text_input("Name or phone")
if st.button("Place COD order (simulated)", disabled=not (cart and ok and name.strip())):
    try:
        oid = place_order(name.strip(), lat, lon, cart)
        if reason: run("INSERT INTO audit_log(at,action,detail) VALUES(:a,'geofence_override',:d)", a=now(), d=f"order {oid}, {d} km: {reason}")
        cart.clear()
        st.success(f"Order #{oid} placed. {g.ETA_FALLBACK}.")
    except ValueError as e:
        st.error(str(e))
