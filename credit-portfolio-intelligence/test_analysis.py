import unittest
from generate_analyze import generate,validate,metrics,groups,bucket

class PortfolioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.rows=generate();cls.latest=[r for r in cls.rows if r['snapshot_month']=='2025-06']
    def test_grain_integrity(self):validate(self.rows);self.assertEqual(len(self.rows),2880);self.assertEqual(len(self.latest),480)
    def test_reproducibility(self):self.assertEqual(self.rows,generate())
    def test_dpd_boundary(self):self.assertEqual([bucket(x) for x in [0,1,29,30,59,60,89,90]],['0 Current','1 DPD 1-29','1 DPD 1-29','2 DPD 30-59','2 DPD 30-59','3 DPD 60-89','3 DPD 60-89','4 DPD 90+'])
    def test_weighted_par(self):
        m=metrics(self.latest); self.assertEqual(m['par30_balance_cop'],sum(r['outstanding_balance'] for r in self.latest if r['days_past_due']>=30));self.assertAlmostEqual(m['par30'],m['par30_balance_cop']/m['outstanding_cop']);self.assertLessEqual(m['par90'],m['par30'])
    def test_group_reconcile(self):
        all_=metrics(self.latest)
        for field in ['product','risk_segment','region','dpd_bucket']:
            group=groups(self.latest,field);self.assertEqual(sum(x['outstanding_cop'] for x in group),all_['outstanding_cop']);self.assertEqual(sum(x['par30_balance_cop'] for x in group),all_['par30_balance_cop'])
    def test_empty(self):self.assertIsNone(metrics([])['par30']);self.assertIsNone(metrics([])['delinquent_rate_30'])
if __name__=='__main__':unittest.main()

