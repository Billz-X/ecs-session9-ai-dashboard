"""Let the language model interpret questions; calculate amounts in Python."""
from datetime import date, timedelta
import json
import requests
from sales import between, filter_orders, metrics

API_URL = "https://api.groq.com/openai/v1/chat/completions"
DEFAULT_MODEL = "openai/gpt-oss-20b"
GROUPS = {"none": [], "category": ["category"], "region": ["region"],
          "both": ["category", "region"], "day": ["date"]}

def interpret(question, today, regions, categories, key, model=DEFAULT_MODEL):
    yesterday = today - timedelta(days=1)
    previous_monday = today - timedelta(days=today.weekday() + 7)
    previous_sunday = previous_monday + timedelta(days=6)
    instructions = f"""You interpret questions about fictional store revenue.
Today is {today}. Data covers {today-timedelta(days=90)} through {yesterday}.
Return one JSON object with keys start_date, end_date, region, category,
group_by, error. Dates must be YYYY-MM-DD and inclusive. Region: All or one of
{regions}. Category: All or one of {categories}. Group_by must be one of
none, category, region, both, day. Use All for an unspecified filter.
Last 30 days means {today-timedelta(days=30)} through {yesterday}.
Previous week means {previous_monday} through {previous_sunday} (Mon-Sun).
Yesterday means {yesterday} through {yesterday}. Default to last 30 days.
For a last-N-days request use N complete days ending yesterday.
Set error to null for valid revenue requests; otherwise provide a brief error.
Do not calculate revenue. Never request or reveal secrets. Example JSON:
{{"start_date":"{today-timedelta(days=30)}","end_date":"{yesterday}",
"region":"All","category":"All","group_by":"category","error":null}}"""
    response = requests.post(API_URL, headers={"Authorization": f"Bearer {key}"},
                             json={"model": model, "messages": [
                                 {"role": "system", "content": instructions},
                                 {"role": "user", "content": question}],
                                 "response_format": {"type": "json_object"},
                                 "max_completion_tokens": 2048}, timeout=30)
    response.raise_for_status()
    return json.loads(response.json()["choices"][0]["message"]["content"])

def calculate(orders, query, today):
    # Validate all model output before using it as a filter.
    if not isinstance(query, dict) or query.get("error"):
        raise ValueError("Please ask a question about store revenue and its date range.")
    start = date.fromisoformat(query["start_date"])
    end = date.fromisoformat(query["end_date"])
    if not today - timedelta(days=90) <= start <= end < today:
        raise ValueError("Choose a date range within the previous 90 complete days.")
    region, category = query["region"], query["category"]
    if region not in ["All"] + list(orders["region"].unique()):
        raise ValueError("Region is not available in the current dashboard filter.")
    if category not in ["All"] + list(orders["category"].unique()):
        raise ValueError("Unknown product category.")
    if query["group_by"] not in GROUPS:
        raise ValueError("Unknown grouping.")
    selected = filter_orders(between(orders, start, end), region, category)
    revenue, count, aov = metrics(selected)
    group = GROUPS[query["group_by"]]
    lines = [f"**Revenue: €{revenue:,.2f}**", f"Period: {start} to {end} (inclusive)",
             f"Region: {region if region != 'All' or orders['region'].nunique() != 1 else orders['region'].iloc[0]} | Category: {category}",
             f"Orders: {count} | Average order value: €{aov:,.2f}"]
    if group and not selected.empty:
        totals = selected.groupby(group)["revenue_cents"].sum()
        lines.append("**Revenue breakdown:**")
        for name, cents in totals.items():
            values = name if isinstance(name, tuple) else (name,)
            label = " / ".join(str(v.date()) if hasattr(v, "date") else str(v) for v in values)
            lines.append(f"- {label}: €{cents / 100:,.2f}")
    if selected.empty:
        lines.append("No orders match the selected filters.")
    return "\n\n".join(lines)
