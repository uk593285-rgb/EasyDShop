# TODO: drop existing file here (your dashboard), then move the data calls below into its components
import os
from datetime import date, timedelta
import streamlit as st
from db.connection import q, run, set_status, settle, NEXT
st.title("Admin Ops")
pw = os.getenv("ADMIN_PASSWORD")
if not pw:
    st.info("Set ADMIN_PASSWORD in secrets to enable this page."); st.stop()
if not st.session_state.get("admin"):
    if st.text_input("Password", type="password") != pw: st.stop()
    st.session_state.admin = True
a, b, c = st.columns(3)
soon = (date.today()+timedelta(30)).isoformat()
alerts = q("SELECT sku,name,batch,expiry,stock FROM products WHERE expiry<=:d OR stock<5 ORDER BY expiry", d=soon)
orders = q("SELECT id,customer,total,status,rider FROM orders ORDER BY id DESC")
a.metric("Orders", len(orders)); b.metric("Stock/expiry alerts", len(alerts))
c.metric("Delivered sales", f"Rs {sum(o['total'] for o in orders if o['status']=='DELIVERED'):.0f}")
t1, t2, t3, t4, t5 = st.tabs(["Inventory","Orders","Zones","COD handover","Audit"])
with t1: st.dataframe(alerts, hide_index=True)
with t2:
    st.dataframe(orders, hide_index=True)
    live = [o for o in orders if o["status"] in NEXT]
    if live:
        o = st.selectbox("Order", live, format_func=lambda o:f"#{o['id']} {o['status']}")
        new = st.selectbox("New status", NEXT[o["status"]])
        rider = st.text_input("Rider", value=o["rider"] or "")
        if st.button("Update"):
            try: set_status(o["id"], new, rider.strip()); st.rerun()
            except ValueError as e: st.error(str(e))
with t3:
    for z in q("SELECT * FROM zones ORDER BY id"):
        x, y = st.columns(2)
        rad = x.number_input(f"{z['name']} radius km", 0.5, 50.0, float(z["radius_km"]), key=f"r{z['id']}")
        on = y.toggle("Active", bool(z["active"]), key=f"a{z['id']}")
        if (rad, int(on)) != (z["radius_km"], z["active"]):
            run("UPDATE zones SET radius_km=:r, active=:a WHERE id=:i", r=rad, a=int(on), i=z["id"])
with t4:
    due = q("SELECT rider, SUM(total) AS due FROM orders WHERE status='DELIVERED' AND settled=0 GROUP BY rider")
    st.dataframe(due, hide_index=True)
    if due:
        who = st.selectbox("Rider ", [d["rider"] for d in due])
        cash = st.number_input("Cash handed over (Rs)", 0.0)
        if st.button("Reconcile"): st.success(f"Variance: Rs {settle(who, cash):.0f}")
with t5:
    st.dataframe(q("SELECT * FROM audit_log ORDER BY id DESC"), hide_index=True)
    st.dataframe(q("SELECT * FROM order_events ORDER BY id DESC"), hide_index=True)
