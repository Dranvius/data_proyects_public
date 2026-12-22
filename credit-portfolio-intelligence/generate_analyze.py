"""Reproducible synthetic lending portfolio; never uses real customer information."""
import calendar,csv,json,random
from datetime import date
from pathlib import Path
from collections import defaultdict

ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data'; REPORTS=ROOT/'reports'
PRODUCTS=['Personal loan','Auto loan','Microcredit']; REGIONS=['Bogota','Medellin','Cali','Barranquilla']
FIELDS=['loan_id','snapshot_date','snapshot_month','product','region','risk_segment','origination_date','term_months','original_principal','outstanding_balance','days_past_due','dpd_bucket']
def save(path,fields,rows):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def bucket(d):
    if d==0:return '0 Current'
    if d<30:return '1 DPD 1-29'
    if d<60:return '2 DPD 30-59'
    if d<90:return '3 DPD 60-89'
    return '4 DPD 90+'
def generate(seed=430):
    rng=random.Random(seed); rows=[]
    for n in range(1,481):
        product=rng.choices(PRODUCTS,[50,25,25])[0]; region=rng.choice(REGIONS); risk=rng.choices(['Low','Medium','High'],[52,36,12])[0]
        original=rng.randrange(2,16)*1_000_000 if product=='Microcredit' else rng.randrange(10,61)*1_000_000 if product=='Auto loan' else rng.randrange(4,36)*1_000_000
        term=rng.choice([24,36,48]); orig_month=rng.randint(1,12); origin=date(2024,orig_month,1); bal=original; dpd=0
        for m in range(1,7):
            # Independent synthetic repayment behavior; not a calibrated risk model.
            threshold={'Low':0.09,'Medium':0.17,'High':0.29}[risk]
            if dpd>0: dpd=0 if rng.random()<0.43 else min(dpd+30,120)
            elif rng.random()<threshold: dpd=rng.choice([10,20,30,45])
            if dpd==0: bal=max(0,bal-original//term)
            snapshot=date(2025,m,calendar.monthrange(2025,m)[1]); rows.append(dict(zip(FIELDS,[f'L{n:04d}',snapshot.isoformat(),snapshot.strftime('%Y-%m'),product,region,risk,origin.isoformat(),term,original,bal,dpd,bucket(dpd)])))
    return rows
def validate(rows):
    keys=set(); last={}
    for r in rows:
        key=(r['loan_id'],r['snapshot_date']); assert key not in keys,'duplicate snapshot';keys.add(key)
        assert 0<=r['outstanding_balance']<=r['original_principal'] and r['days_past_due']>=0
        assert r['dpd_bucket']==bucket(r['days_past_due'])
        assert date.fromisoformat(r['snapshot_date'])>=date.fromisoformat(r['origination_date'])
        if r['loan_id'] in last: assert r['outstanding_balance']<=last[r['loan_id']]
        last[r['loan_id']]=r['outstanding_balance']
    assert len(keys)==480*6
def metrics(rows):
    bal=sum(r['outstanding_balance'] for r in rows); p30=sum(r['outstanding_balance'] for r in rows if r['days_past_due']>=30); p90=sum(r['outstanding_balance'] for r in rows if r['days_past_due']>=90)
    active=[r for r in rows if r['outstanding_balance']>0]; overdue=sum(r['days_past_due']>=30 for r in active)
    return {'active_loans':len(active),'outstanding_cop':bal,'par30_balance_cop':p30,'par90_balance_cop':p90,'par30':p30/bal if bal else None,'par90':p90/bal if bal else None,'delinquent_loans_30':overdue,'delinquent_rate_30':overdue/len(active) if active else None}
def groups(rows,key):
    g=defaultdict(list)
    for r in rows:g[r[key]].append(r)
    return [{key:k,**metrics(g[k])} for k in sorted(g)]
def main():
    rows=generate();validate(rows);save(DATA/'loan_snapshots.csv',FIELDS,rows)
    month=max(r['snapshot_month'] for r in rows);latest=[r for r in rows if r['snapshot_month']==month]; overview=metrics(latest)
    monthly=groups(rows,'snapshot_month'); segments=groups(latest,'risk_segment'); products=groups(latest,'product'); buckets=groups(latest,'dpd_bucket'); regions=groups(latest,'region')
    for name,items in [('monthly',monthly),('risk_segments',segments),('products',products),('dpd_buckets',buckets),('regions',regions)]:save(REPORTS/(name+'.csv'),list(items[0]),items)
    for group in (segments,products,buckets,regions):
        assert sum(x['outstanding_cop'] for x in group)==overview['outstanding_cop'];assert sum(x['par30_balance_cop'] for x in group)==overview['par30_balance_cop']
    assert sum(x['active_loans'] for x in buckets)==overview['active_loans']
    result={'snapshot_date':latest[0]['snapshot_date'],'total_rows':len(rows),'distinct_loans':len({r['loan_id'] for r in rows}),**overview,'monthly':monthly,'risk_segments':segments,'dpd_buckets':buckets}
    REPORTS.mkdir(exist_ok=True);(REPORTS/'summary.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if not isinstance(v,list)},indent=2))
if __name__=='__main__':main()

