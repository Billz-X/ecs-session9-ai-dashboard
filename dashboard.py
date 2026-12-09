"""The same dashboard is used in both Streamlit applications."""
from datetime import timedelta
import streamlit as st
from sales import (business_today, load_orders, filter_orders, between,
                   metrics, daily_revenue, category_revenue)

def show_dashboard():
    today = business_today()
    yesterday = today - timedelta(days=1)
    start = today - timedelta(days=30)
    orders = load_orders(today)
    st.title("Store KPI Dashboard")
    st.caption("Fictional sales data • 900 orders • Rolling 90-day demo • EUR")
    region = st.sidebar.selectbox("Region", ["All"] + sorted(orders["region"].unique()))
    filtered = filter_orders(orders, region=region)
    st.subheader(f"Yesterday — {yesterday:%d %b %Y}")
    revenue, count, aov = metrics(between(filtered, yesterday, yesterday))
    first, second, third = st.columns(3)
    first.metric("Total revenue", f"€{revenue:,.2f}")
    second.metric("Number of orders", count)
    third.metric("Average order value", f"€{aov:,.2f}")
    recent = between(filtered, start, yesterday)
    st.subheader("Daily revenue — last 30 complete days")
    st.line_chart(daily_revenue(recent, start, yesterday))
    st.subheader("Revenue by product category — last 30 complete days")
    st.bar_chart(category_revenue(recent, sorted(orders["category"].unique())))
    st.caption(f"Region: {region} | {start:%d %b %Y} – {yesterday:%d %b %Y}")
    return filtered, today, region
