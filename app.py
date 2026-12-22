"""PO Warehouse & Cash Tracker — Streamlit dashboard.

Links purchase orders to (1) warehouse pallet capacity by ETA week and
(2) payment-due forecast / DPO for finance cash-conversion planning.
All bundled data is fictional.
"""
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="PO Warehouse & Cash Tracker", layout="wide")
st.title("📦 PO Warehouse & Cash Tracker")
st.caption("Purchase orders → pallet arrivals vs warehouse capacity → payment forecast & DPO. Sample data is fictional.")

uploaded = st.sidebar.file_uploader("Upload PO register (CSV)", type="csv")
capacity = st.sidebar.number_input("Warehouse pallet capacity / week", 10, 1000, 60)
df = pd.read_csv(uploaded or "data/sample_purchase_orders.csv", parse_dates=[
    "po_date", "confirmed_eta", "revised_eta", "actual_arrival", "payment_due_date"])
df["eta_week"] = df["revised_eta"].dt.to_period("W").apply(lambda p: p.start_time)
df["pay_week"] = df["payment_due_date"].dt.to_period("W").apply(lambda p: p.start_time)
df["eta_slip_days"] = (df["revised_eta"] - df["confirmed_eta"]).dt.days
open_df = df[~df["status"].isin(["arrived", "paid"])]

c1, c2, c3, c4 = st.columns(4)
c1.metric("Open POs", len(open_df))
c2.metric("Pallets inbound (open)", int(open_df["pallets"].sum()))
c3.metric("Payments due (open, €)", f"{open_df['po_value_eur'].sum():,.0f}")
c4.metric("Avg payment terms / DPO proxy (days)", f"{df['payment_terms_days'].mean():.0f}")

st.subheader("Warehouse: pallets arriving per week vs capacity")
weekly = open_df.groupby("eta_week", as_index=False)["pallets"].sum()
weekly["capacity"] = capacity
weekly["utilisation_%"] = (weekly["pallets"] / capacity * 100).round(0)
fig = px.bar(weekly, x="eta_week", y="pallets", title="Inbound pallets by ETA week")
fig.add_hline(y=capacity, line_dash="dash", annotation_text="Capacity")
st.plotly_chart(fig, use_container_width=True)
overflow = weekly[weekly["utilisation_%"] > 90]
if not overflow.empty:
    st.warning(f"⚠️ {len(overflow)} week(s) above 90% capacity — reschedule ETAs or book overflow space.")
    st.dataframe(overflow, use_container_width=True)

st.subheader("Finance: payment forecast by due week")
pay = open_df.groupby("pay_week", as_index=False)["po_value_eur"].sum()
st.plotly_chart(px.bar(pay, x="pay_week", y="po_value_eur", title="Payments due (€) by week"),
                use_container_width=True)
st.caption("Cash conversion: longer DPO (payment terms) delays outflow; align ETA, GRN and invoice dates so terms start predictably.")

st.subheader("Supplier OTIF & ETA accuracy")
done = df[df["actual_arrival"].notna()].copy()
if not done.empty:
    done["on_time"] = done["actual_arrival"] <= done["confirmed_eta"]
    otif = done.groupby("supplier").agg(deliveries=("po_number", "count"),
                                        on_time_pct=("on_time", lambda s: round(s.mean() * 100)),
                                        avg_slip_days=("eta_slip_days", "mean")).reset_index()
    st.dataframe(otif, use_container_width=True)

st.subheader("At-risk POs (ETA slipped ≥5 days)")
st.dataframe(df[df["eta_slip_days"] >= 5].sort_values("revised_eta"), use_container_width=True)
st.subheader("PO register")
st.dataframe(df.sort_values("revised_eta"), use_container_width=True)
