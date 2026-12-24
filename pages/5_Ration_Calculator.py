import streamlit as st
from db.connection import q
st.title("Ration Calculator")
n = st.number_input("Household members", 1, 30, 5)
budget = st.number_input("Monthly budget (Rs)", 0, value=25000, step=500)
price = {p["sku"]:p for p in q("SELECT * FROM products")}
# packs per person per month: rough demo estimate
PER = {"E001":0.8,"E002":0.4,"E003":1,"E005":1,"E007":0.3,"E008":0.3,"E012":0.2}
total = 0
for sku, rate in PER.items():
    packs = max(1, round(rate*n))
    total += packs*price[sku]["price"]
    st.write(f"{price[sku]['name']} × {packs}")
(st.success if total <= budget else st.error)(f"Estimate Rs {total:,.0f} · balance Rs {budget-total:,.0f}")
st.subheader("Loyalty ledger (1 point per Rs 100)")
who = st.text_input("Name or phone used at checkout")
if who: st.dataframe(q("SELECT order_id,points,at FROM loyalty_ledger WHERE customer=:c", c=who.strip()), hide_index=True)
