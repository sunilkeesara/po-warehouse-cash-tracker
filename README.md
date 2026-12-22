# PO Warehouse & Cash Tracker

**Purchase orders → warehouse pallet planning → payment forecast for cash conversion.**

Procurement, warehouse and finance often plan from the same POs separately:
arrivals surprise the warehouse, payments surprise cash flow. This project
joins them in one dashboard.

![Dashboard preview](assets/dashboard-preview.svg)

## What it does
- **PO register** — upload your CSV or use the fictional sample (60 POs)
- **Warehouse** — pallets arriving per ETA week vs capacity, >90% overflow alerts
- **Finance** — payments due per week, average payment terms (DPO proxy),
  cash-conversion view
- **Suppliers** — OTIF % and ETA slip by supplier
- **At-risk POs** — ETAs slipped ≥5 days

## Run it
```bash
pip install -r requirements.txt
streamlit run app.py
```
Then open the local URL Streamlit prints. Adjust weekly pallet capacity in
the sidebar, or upload your own PO register with the same columns as
`data/sample_purchase_orders.csv`.

## Data columns
`po_number, supplier, country, sku, quantity, units_per_pallet, pallets,
po_date, confirmed_eta, revised_eta, actual_arrival, incoterm,
po_value_eur, payment_terms_days, payment_due_date, status`

All sample suppliers, POs and values are fictional.

## Roadmap
- Excel upload, GRN/invoice status, alerts (ETA change, capacity, payment <7 days)
- Rolling 4-week capacity & cash view, supplier scorecard export

Built by [Sunil Keesara](https://github.com/sunilkeesara) — procurement &
supply chain leader, Europe & APAC.
