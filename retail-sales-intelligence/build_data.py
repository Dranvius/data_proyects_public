"""Deterministic synthetic retail data. Run from any directory: python build_data.py."""
from pathlib import Path
import csv, json, random, sqlite3, datetime as dt

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
random.seed(42)
products = [(1,'Monitor','Technology',720000,490000),(2,'Keyboard','Technology',150000,85000),(3,'Headphones','Technology',210000,120000),(4,'Desk','Home office',590000,390000),(5,'Chair','Home office',420000,280000),(6,'Lamp','Home office',95000,55000),(7,'Notebook','Stationery',18000,9000),(8,'Organizer','Stationery',55000,30000)]
regions = ['Bogota','Medellin','Cali','Barranquilla']
channels = ['Online','Store','Corporate']
orders=[]
for month in range(1,13):
    n=100 + month*8 + (45 if month in (11,12) else 0)
    for _ in range(n):
        id_,_,_,price,cost=random.choice(products)
        qty=random.choices([1,2,3,4],[60,25,10,5])[0]
        discount=random.choice([0,0,5,10,15,20])
        date=f'2025-{month:02d}-{random.randint(1,28):02d}'
        orders.append((len(orders)+1,date,id_,random.choice(regions),random.choice(channels),qty,price,cost,discount))
def write_csv(name, columns, rows):
    with (DATA/name).open('w', newline='', encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(columns); w.writerows(rows)
write_csv('products.csv',['product_id','product','category','list_price','unit_cost'],products)
write_csv('orders.csv',['order_id','order_date','product_id','region','channel','quantity','unit_price','unit_cost','discount_pct'],orders)
db=sqlite3.connect(':memory:')
db.executescript((ROOT/'sql'/'01_schema.sql').read_text(encoding='utf-8'))
db.executemany('INSERT INTO products VALUES (?,?,?,?,?)',products)
db.executemany('INSERT INTO orders VALUES (?,?,?,?,?,?,?,?,?)',orders)
db.executescript((ROOT/'sql'/'02_views.sql').read_text(encoding='utf-8'))
assert db.execute('PRAGMA foreign_key_check').fetchall()==[]
assert db.execute('SELECT COUNT(*) FROM sales').fetchone()[0]==len(orders)
cols=[d[0] for d in db.execute('SELECT * FROM sales').description]
sales=db.execute('SELECT * FROM sales ORDER BY order_id').fetchall()
write_csv('sales.csv',cols,sales)
sql='SELECT COUNT(*), SUM(net_sales), SUM(cogs), SUM(profit), SUM(quantity) FROM sales'
count,revenue,cogs,profit,units=db.execute(sql).fetchone()
assert revenue-cogs==profit
assert db.execute('SELECT SUM(net_sales) FROM monthly').fetchone()[0]==revenue
assert db.execute('SELECT SUM(net_sales) FROM category_performance').fetchone()[0]==revenue
print(json.dumps({'orders':count,'net_sales_cop':revenue,'cogs_cop':cogs,'profit_cop':profit,'margin':profit/revenue,'units':units},indent=2))
for name in ['monthly','category_performance','region_performance','channel_performance']:
    cur=db.execute(f'SELECT * FROM {name}')
    write_csv(name+'.csv',[d[0] for d in cur.description],cur.fetchall())
db.close()

