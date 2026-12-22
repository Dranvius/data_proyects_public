"""Retail warehouse batch ETL. Credentials are provided by DATABASE_URL."""
from __future__ import annotations
import csv
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
import json
import os
from pathlib import Path
import uuid

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'
MONEY=Decimal('0.01')

def read_csv(name):
    with (DATA/name).open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))

def money(value):
    d=Decimal(value)
    if not d.is_finite() or d<0 or d>=Decimal('1000000000000'): raise ValueError('invalid monetary amount')
    return d.quantize(MONEY,rounding=ROUND_HALF_UP)

def dimension_rows(customers, products):
    crm={}; erp={}
    for r in customers:
        key=r['customer_id'].strip()
        if not key or key in crm or not r['city'].strip() or not r['segment'].strip(): raise ValueError('invalid customer dimension')
        crm[key]=(key,r['city'].strip(),r['segment'].strip())
    for r in products:
        key=r['product_id'].strip()
        if not key or key in erp or not r['product_name'].strip() or not r['category'].strip(): raise ValueError('invalid product dimension')
        erp[key]=(key,r['product_name'].strip(),r['category'].strip(),money(r['unit_cost']))
    return crm,erp

def transform(rows, customers, products):
    accepted=[]; rejects=[]; seen=set()
    for i,row in enumerate(rows,1):
        try:
            order=row['order_id'].strip(); line=int(row['line_id']); day=date.fromisoformat(row['order_date']); cid=row['customer_id'].strip(); pid=row['product_id'].strip()
            qty=int(row['quantity']); price=money(row['unit_price']); discount=money(row['discount_pct']); channel=row['channel'].strip()
            if not order or line<=0: raise ValueError('invalid_order_key')
            if (order,line) in seen: raise ValueError('duplicate_order_line')
            if cid not in customers: raise ValueError('unknown_customer')
            if pid not in products: raise ValueError('unknown_product')
            if qty<=0: raise ValueError('nonpositive_quantity')
            if discount>100: raise ValueError('discount_out_of_range')
            if channel not in {'Online','Store','B2B'}: raise ValueError('unknown_channel')
            accepted.append((order,line,day,cid,pid,qty,price,discount,channel,products[pid][3]));seen.add((order,line))
        except (ValueError,KeyError,TypeError,InvalidOperation) as exc:
            rejects.append((i,str(exc),row))
    return accepted,rejects

def control_totals(rows):
    sales=sum(((r[5]*r[6]*(1-r[7]/100)).quantize(MONEY,rounding=ROUND_HALF_UP) for r in rows),Decimal('0'))
    cost=sum(((r[5]*r[9]).quantize(MONEY,rounding=ROUND_HALF_UP) for r in rows),Decimal('0'))
    return {'lines':len(rows),'net_sales':str(sales),'cogs':str(cost),'gross_profit':str(sales-cost)}

def prepared():
    raw={n:read_csv(n) for n in ('crm_customers.csv','erp_products.csv','erp_orders.csv')}
    customers,products=dimension_rows(raw['crm_customers.csv'],raw['erp_products.csv'])
    records,rejects=transform(raw['erp_orders.csv'],customers,products)
    return raw,customers,products,records,rejects

def load(url):
    import psycopg
    from psycopg.types.json import Jsonb
    run_id=uuid.uuid4()
    ddl=(ROOT/'sql'/'01_schema.sql').read_text(encoding='utf-8')
    with psycopg.connect(url) as conn:
        conn.execute(ddl)
        conn.execute("INSERT INTO audit.etl_run(run_id,source_file,status) VALUES (%s,%s,'running')",(run_id,'erp_orders.csv'))
    try:
        raw,customers,products,records,rejects=prepared()
        with psycopg.connect(url) as conn, conn.cursor() as cur:
            # Prevent simultaneous warehouse writes; lock releases automatically on commit/rollback.
            cur.execute('SELECT pg_advisory_xact_lock(746102)')
            cur.executemany('INSERT INTO bronze.raw_record VALUES (%s,%s,%s,%s)',[(run_id,n,i,Jsonb(row)) for n,rows in raw.items() for i,row in enumerate(rows,1)])
            cur.executemany('INSERT INTO audit.rejected_order VALUES (%s,%s,%s,%s)',[(run_id,i,reason,Jsonb(row)) for i,reason,row in rejects])
            cur.executemany('INSERT INTO silver.customers VALUES (%s,%s,%s) ON CONFLICT(customer_id) DO UPDATE SET city=EXCLUDED.city,segment=EXCLUDED.segment',list(customers.values()))
            cur.executemany('INSERT INTO silver.products VALUES (%s,%s,%s,%s) ON CONFLICT(product_id) DO UPDATE SET product_name=EXCLUDED.product_name,category=EXCLUDED.category,unit_cost=EXCLUDED.unit_cost',list(products.values()))
            cur.executemany('''INSERT INTO silver.orders VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                ON CONFLICT(order_id,line_id) DO UPDATE SET order_date=EXCLUDED.order_date,customer_id=EXCLUDED.customer_id,product_id=EXCLUDED.product_id,quantity=EXCLUDED.quantity,unit_price=EXCLUDED.unit_price,discount_pct=EXCLUDED.discount_pct,channel=EXCLUDED.channel,unit_cost=EXCLUDED.unit_cost''',records)
            cur.execute((ROOT/'sql'/'02_warehouse.sql').read_text(encoding='utf-8'))
            cur.execute('SELECT count(*),coalesce(sum(round(quantity*unit_price*(1-discount_pct/100),2)),0),coalesce(sum(round(quantity*unit_cost,2)),0) FROM silver.orders'); silver=cur.fetchone()
            cur.execute('SELECT count(*),coalesce(sum(net_sales),0),coalesce(sum(cogs),0) FROM gold.fact_sales'); gold=cur.fetchone()
            if silver!=gold or len(records)+len(rejects)!=len(raw['erp_orders.csv']): raise RuntimeError('reconciliation failed')
            cur.execute("UPDATE audit.etl_run SET status='success',completed_at=now(),source_rows=%s,accepted_rows=%s,rejected_rows=%s,warehouse_rows=%s WHERE run_id=%s",(len(raw['erp_orders.csv']),len(records),len(rejects),gold[0],run_id))
        print(json.dumps({'run_id':str(run_id),'source_rows':len(raw['erp_orders.csv']),'accepted_rows':len(records),'rejected_rows':len(rejects),'warehouse_rows':gold[0],'net_sales':str(gold[1]),'cogs':str(gold[2]),'gross_profit':str(gold[1]-gold[2])},indent=2))
    except Exception as exc:
        with psycopg.connect(url) as conn:
            conn.execute("UPDATE audit.etl_run SET status='failed',completed_at=now(),details=%s WHERE run_id=%s",(type(exc).__name__,run_id))
        raise

if __name__=='__main__':
    if '--dry-run' in __import__('sys').argv:
        raw,customers,products,records,rejects=prepared()
        print(json.dumps({'source_rows':len(raw['erp_orders.csv']),'accepted_rows':len(records),'rejected_rows':len(rejects),'rejection_reasons':[r[1] for r in rejects],**control_totals(records)},indent=2))
    else: load(os.environ['DATABASE_URL'])

