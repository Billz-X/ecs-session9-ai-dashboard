import json
import unittest
from datetime import date, timedelta
from unittest.mock import patch, Mock
from sales import load_orders, between, filter_orders, metrics
from assistant import interpret, calculate

TODAY = date(2026, 12, 9)

class AssistantTests(unittest.TestCase):
    def setUp(self):
        self.orders = load_orders(TODAY)
        self.query = {"start_date": "2026-11-09", "end_date": "2026-12-08",
                      "region": "All", "category": "All", "group_by": "category", "error": None}

    def test_last_30_days(self):
        result = calculate(self.orders, self.query, TODAY)
        total, count, _ = metrics(between(self.orders, date(2026, 11, 9), date(2026, 12, 8)))
        self.assertIn(f"€{total:,.2f}", result)
        self.assertEqual(count, 300)
        for category in self.orders.category.unique():
            self.assertIn(category, result)

    def test_previous_calendar_week(self):
        query = dict(self.query, start_date="2026-11-30", end_date="2026-12-06", group_by="region")
        result = calculate(self.orders, query, TODAY)
        total, count, _ = metrics(between(self.orders, date(2026, 11, 30), date(2026, 12, 6)))
        self.assertIn(f"€{total:,.2f}", result)
        self.assertEqual(count, 70)
        for region in self.orders.region.unique():
            self.assertIn(region, result)

    def test_specific_filter(self):
        query = dict(self.query, region="South", category="Electronics", group_by="none")
        result = calculate(self.orders, query, TODAY)
        selected = filter_orders(between(self.orders, date(2026,11,9), date(2026,12,8)), "South", "Electronics")
        self.assertIn(f"€{metrics(selected)[0]:,.2f}", result)

    def test_invalid_queries(self):
        for update in [{"start_date":"2020-01-01"}, {"end_date":"2026-12-09"},
                       {"region":"Unknown"}, {"category":"Unknown"}, {"group_by":"unknown"}]:
            with self.assertRaises(ValueError):
                calculate(self.orders, dict(self.query, **update), TODAY)

    @patch("assistant.requests.post")
    def test_mock_api(self, post):
        response = Mock()
        response.json.return_value = {"choices":[{"message":{"content":json.dumps(self.query)}}]}
        post.return_value = response
        key = "test-placeholder-only"
        query = interpret("Revenue last 30 days by category", TODAY, ["North"], ["Books"], key)
        self.assertEqual(query, self.query)
        self.assertEqual(post.call_args.kwargs["headers"]["Authorization"], "Bearer " + key)
        self.assertNotIn(key, json.dumps(post.call_args.kwargs["json"]))
        self.assertIn("2026-11-30", post.call_args.kwargs["json"]["messages"][0]["content"])

if __name__ == "__main__":
    unittest.main()
