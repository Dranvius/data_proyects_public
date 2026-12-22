"""Deterministic ERP and CRM fixtures, including four deliberate data defects."""
import csv
import datetime as dt
import random
from pathlib import Path

DATA=Path(__file__).resolve().parent/'data'
DATA.mkdir(exist_ok=True)
def save(name, fields, records):
    with (DATA/name).open('w', newline='', encoding='utf-8') as f:
        writer=csv.writer(f); writer.writerow(fields); writer.writerows(records)
def main():
    r=random.Random(2026)
    products=[('P001','Laptop Stand','Accessories',55000),('P002','Monitor','Electronics',420000),('P003','Desk Lamp','Home Office',45000),('P004','Keyboard','Electronics',65000),('P005','Office Chair','Home Office',245000),('P006','Mouse','Accessories',25000)]
    customers=[(f'C{i:03d}',r.choice(['Bogota','Medellin','Cali','Barranquilla']),r.choice(['Consumer','Small Business','Corporate'])) for i in range(1,101)]
    rows=[]
    for i in range(1,1001):
        sku,name,category,cost=r.choice(products)
        day=dt.date(2025,1,1)+dt.timedelta(days=r.randrange(365))
        qty=r.randint(1,4); price=cost*2; discount=r.choice([0,5,10,15])
        rows.append((f'O{i:05d}',1,day.isoformat(),r.choice(customers)[0],sku,qty,price,discount,r.choice(['Online','Store','B2B'])))
    rows.extend([rows[0],('BAD01',1,'2025-02-30','C001','P001',1,110000,0,'Online'),('BAD02',1,'2025-03-01','UNKNOWN','P001',1,110000,0,'Store'),('BAD03',1,'2025-04-01','C001','P001',-1,110000,0,'Online')])
    save('crm_customers.csv',['customer_id','city','segment'],customers)
    save('erp_products.csv',['product_id','product_name','category','unit_cost'],products)
    save('erp_orders.csv',['order_id','line_id','order_date','customer_id','product_id','quantity','unit_price','discount_pct','channel'],rows)
if __name__=='__main__': main()

