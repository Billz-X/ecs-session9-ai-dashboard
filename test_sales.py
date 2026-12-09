import unittest
from datetime import date, timedelta
from unittest.mock import patch, Mock
import json
from sales import load_orders, filter_orders, between, metrics, daily_revenue, category_revenue
from assistant import calculate, interpret

class SalesTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 9)
        self.orders = load_orders(self.today)
        self.start = self.today - timedelta(days=30)
        self.end = self.today - timedelta(days=1)

    def test_dataset(self):
        self.assertEqual(len(self.orders), 900)
        self.assertEqual(self.orders.order_id.nunique(), 900)
        self.assertEqual(self.orders.date.nunique(), 90)
        self.assertTrue((self.orders.quantity > 0).all())
        self.assertTrue((self.orders.unit_price_cents > 0).all())

    def test_yesterday(self):
        y = between(self.orders, self.end, self.end)
        total, count, aov = metrics(y)
        self.assertEqual(count, 10)
        self.assertAlmostEqual(total, sum(y.quantity * y.unit_price_cents)/100)
        self.assertAlmostEqual(aov, total/count)

    def test_charts(self):
        rows = between(self.orders, self.start, self.end)
        self.assertEqual(len(rows), 300)
        self.assertEqual(len(daily_revenue(rows, self.start, self.end)), 30)
        self.assertAlmostEqual(daily_revenue(rows,self.start,self.end).sum(), metrics(rows)[0])
        self.assertAlmostEqual(category_revenue(rows, sorted(rows.category.unique())).sum(), metrics(rows)[0])

    def test_region_filter(self):
        subset = filter_orders(self.orders, region='North')
        self.assertTrue((subset.region == 'North').all())
        self.assertLess(metrics(subset)[0], metrics(self.orders)[0])
        rows=between(subset,self.start,self.end)
        self.assertAlmostEqual(daily_revenue(rows,self.start,self.end).sum(),metrics(rows)[0])
        self.assertAlmostEqual(category_revenue(rows, sorted(self.orders.category.unique())).sum(),metrics(rows)[0])

    def test_empty(self):
        self.assertEqual(metrics(self.orders.iloc[:0]), (0,0,0))

    def query(self, group='none', region='All', category='All'):
        return {'start_date':str(self.start),'end_date':str(self.end),'region':region,
                'category':category,'group_by':group,'error':None}

    def test_assistant_categories(self):
        q = self.query('category')
        answer = calculate(self.orders, q, self.today)
        rows = between(self.orders,self.start,self.end)
        self.assertIn(f'€{metrics(rows)[0]:,.2f}', answer)
        for name,cents in rows.groupby('category').revenue_cents.sum().items():
            self.assertIn(f'{name}: €{cents/100:,.2f}', answer)

    def test_assistant_previous_week(self):
        q = self.query('region')
        q.update(start_date='2026-11-30',end_date='2026-12-06')
        answer = calculate(self.orders,q,self.today)
        rows = between(self.orders,date(2026,11,30),date(2026,12,6))
        self.assertIn(f'€{metrics(rows)[0]:,.2f}',answer)
        for name,cents in rows.groupby('region').revenue_cents.sum().items():
            self.assertIn(f'{name}: €{cents/100:,.2f}',answer)

    def test_assistant_region_and_category(self):
        q=self.query('none','North','Books')
        rows=filter_orders(between(self.orders,self.start,self.end),'North','Books')
        self.assertIn(f'€{metrics(rows)[0]:,.2f}',calculate(self.orders,q,self.today))

    def test_invalid_date(self):
        q=self.query();q['end_date']=str(self.today)
        with self.assertRaises(ValueError):calculate(self.orders,q,self.today)

    def test_invalid_group(self):
        with self.assertRaises(ValueError):calculate(self.orders,self.query('unsupported'),self.today)

    def test_mock_api(self):
        q=self.query('category');response=Mock()
        response.json.return_value={'choices':[{'message':{'content':json.dumps(q)}}]}
        with patch('assistant.requests.post',return_value=response) as post:
            self.assertEqual(interpret('Revenue by category',self.today,['North'],['Books'],'test-key'),q)
            self.assertEqual(post.call_args.kwargs['headers']['Authorization'],'Bearer test-key')
            self.assertEqual(post.call_args.kwargs['json']['response_format'],{'type':'json_object'})
            self.assertNotIn('test-key',str(post.call_args.kwargs['json']))

if __name__ == '__main__': unittest.main()
