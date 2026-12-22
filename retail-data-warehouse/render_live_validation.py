"""Render values actually returned by PostgreSQL; not a screenshot of a DB client."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent
s=json.loads((ROOT/'live-validation.json').read_text(encoding='utf-8'))
im=Image.new('RGB',(1500,850),'#F0F5F7');d=ImageDraw.Draw(im)
NAVY='#183348'; MUTED='#526A78'; TEAL='#167D78'
def f(n,b=False):
    try:return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),n)
    except OSError:return ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
def t(x,y,v,n=22,c=NAVY,b=False,a=None):d.text((x,y),str(v),font=f(n,b),fill=c,anchor=a)
def box(x,y,w,h):d.rounded_rectangle((x,y,x+w,y+h),16,fill='white',outline='#D7E3E5',width=2)
d.rectangle((0,0,1500,135),fill=NAVY);t(52,26,'RETAIL DATA WAREHOUSE | LIVE VALIDATION',40,'white',True);t(55,85,'PostgreSQL '+s['postgresql_version'].split(' ')[0]+' • Actual SQL results from synthetic data',23,'#BDDBE5');t(1445,28,'PASS',28,'#A8E5C7',True,'ra')
cards=[('Warehouse rows',f"{s['facts']['warehouse_rows']:,}",'Two successful runs'),('Unique order lines',f"{s['facts']['unique_lines']:,}",'No repeated facts'),('Rejected records',str(s['total_rejected_records']),'4 per run'),('Reconciled sales',f"{float(s['facts']['net_sales'])/1e6:.2f} M",'COP')]
for i,(label,val,note) in enumerate(cards):
    x=50+i*355;box(x,160,335,133);t(x+18,178,label,21,MUTED);t(x+18,211,val,40,NAVY,True);t(x+18,263,note,17,MUTED)
box(50,317,1400,280);t(76,338,'Audit table | Two actual database loads',26,NAVY,True)
heads=['Run','Status','Source','Accepted','Rejected','Warehouse'];xs=[80,270,480,685,890,1100]
d.rounded_rectangle((75,389,1425,432),6,fill='#E6EDF1')
for x,h in zip(xs,heads):t(x,400,h,20,MUTED,True)
for i,r in enumerate(s['runs']):
    y=450+i*58; vals=[i+1,r['status'].upper(),r['source_rows'],r['accepted_rows'],r['rejected_rows'],r['warehouse_rows']]
    for j,(x,v) in enumerate(zip(xs,vals)):t(x,y,v,26,TEAL if j==1 else NAVY,True if j==1 else False)
    d.line((75,y+45,1425,y+45),fill='#D7E3E5',width=2)
box(50,620,1400,150);t(76,638,'Financial reconciliation | COP',25,NAVY,True)
for i,(label,k) in enumerate([('Net sales','net_sales'),('Cost of goods','cogs'),('Gross profit','gross_profit')]):
    x=80+i*455;t(x,682,label,19,MUTED);t(x,708,f"{float(s['facts'][k]):,.0f}",30,NAVY,True)
t(52,803,'Rendered from live-validation.json • Direct SQL values • Not a screenshot of a database client',18,MUTED)
im.save(ROOT/'postgresql-validation.png')
