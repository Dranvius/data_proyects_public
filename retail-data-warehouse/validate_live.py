"""Check a clean two-run demo database and export direct PostgreSQL results."""
import json
import os
from pathlib import Path
import psycopg
from psycopg.rows import dict_row

ROOT=Path(__file__).resolve().parent
with psycopg.connect(os.environ['DATABASE_URL'],row_factory=dict_row) as con:
    version=con.execute('SHOW server_version').fetchone()['server_version']
    facts=con.execute('''SELECT count(*) AS warehouse_rows, count(DISTINCT (order_id,line_id)) AS unique_lines,
      sum(net_sales) AS net_sales, sum(cogs) AS cogs, sum(gross_profit) AS gross_profit FROM gold.fact_sales''').fetchone()
    runs=con.execute('''SELECT status,source_rows,accepted_rows,rejected_rows,warehouse_rows
      FROM audit.etl_run ORDER BY started_at''').fetchall()
    rejected=con.execute('SELECT count(*) AS rejected_rows FROM audit.rejected_order').fetchone()['rejected_rows']
    monthly=con.execute('SELECT * FROM gold.v_monthly_sales ORDER BY year,month').fetchall()
    assert facts['warehouse_rows']==facts['unique_lines']==1000
    assert facts['net_sales']==656846500 and facts['cogs']==355540000 and facts['gross_profit']==301306500
    assert len(runs)==2 and all(r=={'status':'success','source_rows':1004,'accepted_rows':1000,'rejected_rows':4,'warehouse_rows':1000} for r in runs)
    assert rejected==8
    assert sum(r['net_sales'] for r in monthly)==facts['net_sales']
    report={'postgresql_version':version,'facts':facts,'runs':runs,'total_rejected_records':rejected,'monthly':monthly,'checks':'PASS'}
    (ROOT/'live-validation.json').write_text(json.dumps(report,default=str,indent=2),encoding='utf-8')
    print(json.dumps(report,default=str,indent=2))
