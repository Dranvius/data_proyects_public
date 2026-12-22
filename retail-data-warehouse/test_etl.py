import unittest
from decimal import Decimal
from etl import prepared,transform,control_totals

class TransformTests(unittest.TestCase):
    def setUp(self): self.raw,self.customers,self.products,self.rows,self.rejects=prepared()
    def test_fixture_counts(self):
        self.assertEqual(len(self.raw['erp_orders.csv']),1004)
        self.assertEqual(len(self.rows),1000)
        self.assertEqual(len(self.rejects),4)
        self.assertEqual(len({r[:2] for r in self.rows}),1000)
    def test_reasons(self):
        reasons=[r[1] for r in self.rejects]
        self.assertIn('duplicate_order_line',reasons); self.assertIn('unknown_customer',reasons); self.assertIn('nonpositive_quantity',reasons)
    def test_deterministic(self):
        self.assertEqual((self.rows,self.rejects),transform(self.raw['erp_orders.csv'],self.customers,self.products))
    def test_reconciliation(self):
        c=control_totals(self.rows)
        self.assertEqual(Decimal(c['net_sales'])-Decimal(c['cogs']),Decimal(c['gross_profit']))
    def test_invalid_product_and_discount(self):
        row=dict(self.raw['erp_orders.csv'][0]); row['product_id']='NOPE'; row['discount_pct']='101'
        ok,bad=transform([row],self.customers,self.products);self.assertEqual(len(ok),0);self.assertEqual(bad[0][1],'unknown_product')
        row['product_id']='P001';ok,bad=transform([row],self.customers,self.products);self.assertEqual(bad[0][1],'discount_out_of_range')

if __name__=='__main__': unittest.main()

