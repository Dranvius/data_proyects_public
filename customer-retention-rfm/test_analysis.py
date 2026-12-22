import unittest
from collections import defaultdict
from datetime import date
from analysis import generate, analyze, connect


class TestAnalysis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = generate()
        cls.s = analyze(cls.rows)

    def test_reproducible_unique_and_valid(self):
        self.assertEqual(self.rows, generate())
        self.assertEqual(len({r[0] for r in self.rows}), len(self.rows))
        self.assertTrue(all(r[3]>0 and '2025-01-01'<=r[2]<'2025-07-01' for r in self.rows))

    def test_metrics_independent_python(self):
        by = defaultdict(list)
        for r in self.rows: by[r[1]].append(r)
        self.assertEqual(self.s['customers'],len(by))
        self.assertEqual(self.s['orders'],len(self.rows))
        self.assertEqual(self.s['revenue_cop'],sum(r[3] for r in self.rows))
        self.assertAlmostEqual(self.s['repeat_rate'],sum(len(v)>=2 for v in by.values())/len(by))

    def test_segments_partition(self):
        for key in ('customers','orders','revenue_cop'):
            self.assertEqual(sum(r[key] for r in self.s['segments']),self.s[key])
        self.assertEqual(len({r['customer_id'] for r in self.s['rfm']}),600)

    def test_cohorts_independent_python(self):
        months=defaultdict(set)
        for r in self.rows: months[r[1]].add(r[2][:7])
        for cell in self.s['cohorts']:
            members=[m for m in months.values() if min(m)==cell['cohort']]
            self.assertEqual(cell['cohort_size'],len(members))
            active=sum(cell['activity_month'] in m for m in members)
            self.assertEqual(cell['active_customers'],active)
            self.assertAlmostEqual(cell['retention_rate'],active/len(members))
        self.assertEqual(len(self.s['cohorts']),21)

    def test_zero_vs_unobservable(self):
        sample=analyze([(1,1,'2025-01-01',100),(2,2,'2025-06-01',200)])
        self.assertEqual(next(r for r in sample['cohorts'] if r['cohort']=='2025-01' and r['month_offset']==1)['retention_rate'],0)
        self.assertEqual(len([r for r in sample['cohorts'] if r['cohort']=='2025-06']),1)

    def test_rfm_recency_boundary(self):
        rows=[(i,i,d,100) for i,d in enumerate(['2025-04-01','2025-04-02','2025-05-01','2025-05-02'],1)]
        for r in analyze(rows)['rfm']:
            days=(date(2025,7,1)-date.fromisoformat(r['last_purchase'])).days
            self.assertEqual(r['recency_days'],days)
            self.assertEqual(r['segment'],'Dormant' if days>90 else 'At risk' if days>60 else 'New / one-time')

    def test_monthly_revenue_and_orders(self):
        for k in ('orders','revenue_cop'):
            self.assertEqual(sum(r[k] for r in self.s['monthly']),self.s[k])


if __name__=='__main__': unittest.main()

