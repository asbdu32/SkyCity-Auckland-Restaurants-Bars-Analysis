"""Streamlit dashboard for the SkyCity Auckland Restaurants & Bars project.

Place this file and the Excel workbook in the same folder, then run:
    streamlit run app.py
"""
from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st

st.set_page_config(page_title="SkyCity Auckland Restaurants & Bars", page_icon="🍽️", layout="wide")
st.title("🍽️ SkyCity Auckland Restaurants & Bars")
st.caption("Order channel performance, market share and profitability analytics")

CHANNELS = {
    "In-Store": "InStoreOrders",
    "Uber Eats": "UberEatsOrders",
    "DoorDash": "DoorDashOrders",
    "Self Delivery": "SelfDeliveryOrders",
}
DEFAULT_FILES = [
    "SkyCity_Auckland_Restaurants_Bars_Excel_Project(3).xlsx",
    "SkyCity_Auckland_Restaurants_Bars_Excel_Project.xlsx",
    "SkyCity_Auckland_Restaurants_Bars_Excel_Project(2).xlsx",
    "SkyCity_Auckland_Restaurants_Bars_Excel_Project(1).xlsx",
]

@st.cache_data
def load_excel(file_bytes, file_name):
    book = pd.ExcelFile(file_bytes)
    sheet = "Calculated_Data" if "Calculated_Data" in book.sheet_names else book.sheet_names[0]
    return pd.read_excel(file_bytes, sheet_name=sheet)

uploaded = st.sidebar.file_uploader("Upload SkyCity Excel workbook", type=["xlsx"])
local_file = next((Path(f) for f in DEFAULT_FILES if Path(f).exists()), None)
if uploaded is not None:
    df = load_excel(uploaded, uploaded.name)
    source_name = uploaded.name
elif local_file:
    df = load_excel(local_file, local_file.name)
    source_name = local_file.name
else:
    st.error("Excel dataset not found. Put the workbook beside app.py or upload it using the sidebar.")
    st.stop()

required = list(CHANNELS.values())
missing = [c for c in required if c not in df.columns]
if missing:
    st.error(f"The workbook is missing required order columns: {', '.join(missing)}")
    st.stop()

for col in required + ["MonthlyOrders", "AOV", "Total Revenue", "Total Net Profit"]:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

filtered = df.copy()
st.sidebar.header("Filters")
for col, label in [("CuisineType", "Cuisine"), ("Segment", "Segment"), ("Subregion", "Subregion")]:
    if col in filtered.columns:
        values = sorted(filtered[col].dropna().astype(str).unique().tolist())
        selected = st.sidebar.multiselect(label, values)
        if selected:
            filtered = filtered[filtered[col].astype(str).isin(selected)]

order_totals = filtered[required].sum()
total_orders = float(order_totals.sum())
shares = order_totals / total_orders if total_orders else order_totals * 0
agg_share = ((order_totals.get("UberEatsOrders", 0) + order_totals.get("DoorDashOrders", 0)) / total_orders * 100) if total_orders else 0
instore_share = (order_totals.get("InStoreOrders", 0) / total_orders * 100) if total_orders else 0
diversification = 1 - float((shares ** 2).sum()) if total_orders else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Restaurants / records", f"{filtered['RestaurantID'].nunique():,}" if "RestaurantID" in filtered else f"{len(filtered):,}")
c2.metric("Channel orders", f"{total_orders:,.0f}")
c3.metric("Aggregator dependence", f"{agg_share:.2f}%")
c4.metric("In-store reliance", f"{instore_share:.2f}%")
c5.metric("Diversification score", f"{diversification:.3f}")

tab1, tab2, tab3, tab4 = st.tabs(["Channel Overview", "Subregion", "Cuisine", "Revenue & Profit"])

with tab1:
    left, right = st.columns(2)
    with left:
        st.subheader("Orders by channel")
        channel_view = pd.DataFrame({"Orders": order_totals.values}, index=list(CHANNELS.keys()))
        st.bar_chart(channel_view)
    with right:
        st.subheader("Channel order share")
        share_view = pd.DataFrame({"Share (%)": shares.values * 100}, index=list(CHANNELS.keys()))
        st.bar_chart(share_view)
    st.dataframe(pd.DataFrame({
        "Channel": list(CHANNELS.keys()),
        "Orders": [int(order_totals[c]) for c in required],
        "Order Share (%)": [float(shares[c] * 100) for c in required],
    }), use_container_width=True, hide_index=True)

with tab2:
    st.subheader("Channel performance by subregion")
    if "Subregion" in filtered.columns:
        grouped = filtered.groupby("Subregion")[required].sum()
        denom = grouped.sum(axis=1).replace(0, np.nan)
        pct = grouped.div(denom, axis=0).fillna(0) * 100
        pct.columns = list(CHANNELS.keys())
        st.bar_chart(pct)
        dominance = grouped.rename(columns={v:k for k,v in CHANNELS.items()})
        result = grouped.copy()
        result["Dominant Channel"] = dominance.idxmax(axis=1)
        result["Total Orders"] = grouped.sum(axis=1)
        st.dataframe(result.reset_index(), use_container_width=True, hide_index=True)
    else:
        st.info("The workbook has no Subregion column.")

with tab3:
    st.subheader("Cuisine versus channel")
    if "CuisineType" in filtered.columns:
        grouped = filtered.groupby("CuisineType")[required].sum()
        denom = grouped.sum(axis=1).replace(0, np.nan)
        pct = grouped.div(denom, axis=0).fillna(0) * 100
        pct.columns = list(CHANNELS.keys())
        st.bar_chart(pct)
        st.dataframe(grouped.reset_index(), use_container_width=True, hide_index=True)
    else:
        st.info("The workbook has no CuisineType column.")

with tab4:
    st.subheader("Revenue and profitability")
    if {"RestaurantName", "Total Revenue", "Total Net Profit"}.issubset(filtered.columns):
        performance = filtered.groupby("RestaurantName", as_index=False).agg(
            Revenue=("Total Revenue", "sum"),
            Net_Profit=("Total Net Profit", "sum"),
        )
        performance["Profit Margin (%)"] = np.where(
            performance["Revenue"] != 0,
            performance["Net_Profit"] / performance["Revenue"] * 100,
            0,
        )
        top = performance.sort_values("Revenue", ascending=False).head(10)
        st.bar_chart(top.set_index("RestaurantName")[["Revenue", "Net_Profit"]])
        st.dataframe(top, use_container_width=True, hide_index=True)
    else:
        st.info("Revenue/profit columns are not available in this workbook.")

st.sidebar.divider()
st.sidebar.caption(f"Data source: {source_name}")
st.sidebar.caption(f"Rows after filters: {len(filtered):,}")
