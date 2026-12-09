"""Load synthetic orders and calculate dashboard results."""
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo
import pandas as pd

DATA_PATH = Path(__file__).with_name("orders.csv")

def business_today():
    # Use the store's German time zone, also when hosted abroad.
    return datetime.now(ZoneInfo("Europe/Berlin")).date()

def load_orders(today=None):
    today = today or business_today()
    orders = pd.read_csv(DATA_PATH)
    # Rolling dates keep the fictional demo current every day.
    orders["date"] = pd.Timestamp(today) - pd.to_timedelta(orders["days_ago"], unit="D")
    orders["revenue_cents"] = orders["quantity"] * orders["unit_price_cents"]
    return orders

def filter_orders(orders, region="All", category="All"):
    result = orders
    if region != "All":
        result = result[result["region"] == region]
    if category != "All":
        result = result[result["category"] == category]
    return result

def between(orders, start, end):
    return orders[orders["date"].between(pd.Timestamp(start), pd.Timestamp(end))]

def metrics(orders):
    total = int(orders["revenue_cents"].sum())
    count = int(orders["order_id"].nunique())
    return total / 100, count, total / 100 / count if count else 0.0

def daily_revenue(orders, start, end):
    dates = pd.date_range(start, end, freq="D")
    return (orders.groupby("date")["revenue_cents"].sum()
            .reindex(dates, fill_value=0) / 100).rename("Revenue (€)")

def category_revenue(orders, categories):
    return (orders.groupby("category")["revenue_cents"].sum()
            .reindex(categories, fill_value=0) / 100).rename("Revenue (€)")
