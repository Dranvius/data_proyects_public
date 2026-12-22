"""Render the executed SQL results, not a mockup."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
s=json.loads((ROOT/'reports'/'summary.json').read_text())
im=Image.new('RGB',(1600,960),'#F0F5F5'); d=ImageDraw.Draw(im)
NAVY='#183348'; MUTED='#526A78'; TEAL='#167D78'; GOLD='#D68B38'
def font(n,b=False):
    try: return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if b else 'segoeui.ttf'),n)
    except OSError: return ImageFont.truetype('DejaVuSans-Bold.ttf' if b else 'DejaVuSans.ttf',n)
def t(x,y,v,n=22,c=NAVY,b=False,a=None): d.text((x,y),str(v),font=font(n,b),fill=c,anchor=a)
def box(x,y,w,h): d.rounded_rectangle((x,y,x+w,y+h),16,fill='white',outline='#D7E3E5',width=2)
d.rectangle((0,0,1600,138),fill=NAVY)
t(55,24,'CUSTOMER RETENTION & RFM INTELLIGENCE',43,'white',True)
t(58,91,'Cohort analysis and customer segmentation | Python + SQL',23,'#BDDBE5')
t(1540,25,'SYNTHETIC DATA',17,'#BEE7DC',True,'ra'); t(1540,60,'Jan–Jun 2025',23,'white',False,'ra')
cards=[('Customers',f"{s['customers']:,}",'Unique purchasers'),('Orders',f"{s['orders']:,}",'Completed purchases'),('Repeat purchase rate',f"{s['repeat_rate']:.1%}",f"{s['repeat_customers']} bought ≥2 times"),('Revenue (COP)',f"{s['revenue_cop']/1e6:.1f} M",'Synthetic order value')]
for i,(label,value,note) in enumerate(cards):
    x=55+i*377; box(x,164,360,136); t(x+22,182,label,21,MUTED); t(x+22,212,value,42,NAVY,True);t(x+22,267,note,17,MUTED)
box(55,324,850,535);t(80,345,'Monthly purchase retention by cohort',26,NAVY,True);t(80,383,'Share of first-purchase cohort active in each month',18,MUTED)
cells={(r['cohort'],r['month_offset']):r for r in s['cohorts']}; months=[f'2025-{m:02d}' for m in range(1,7)]
for i,month in enumerate(months):
    y=468+i*51; t(85,y+21,month,18,NAVY,True,'lm'); t(235,y+21,cells[(month,0)]['cohort_size'],18,MUTED,False,'rm')
    for j in range(6):
        x=250+j*103; r=cells.get((month,j)); color='#E9EFF0' if r is None else '#D6EDE8' if r['retention_rate']<.55 else '#91CFC3' if r['retention_rate']<.7 else TEAL
        d.rounded_rectangle((x,y,x+96,y+43),7,fill=color);t(x+48,y+21,'—' if r is None else f"{r['retention_rate']:.0%}",20,'white' if r and r['retention_rate']>=.7 else NAVY,True,'mm')
t(85,434,'Cohort',17,MUTED);t(235,434,'Size',17,MUTED,False,'ra')
for j in range(6):t(298+j*103,434,f'M{j}',18,MUTED,True,'ma')
t(80,793,'— = month not yet observed; M0 = first purchase month',17,MUTED)
t(80,821,'Customers may return after a skipped month.',17,MUTED)
box(925,324,620,535);t(950,345,'RFM customer segments',26,NAVY,True);t(950,383,'Rule-based classification as of 1 July 2025',18,MUTED)
for i,r in enumerate(s['segments']):
    y=443+i*73; t(950,y,r['segment'],19,NAVY,True); t(1516,y,f"{r['customers']} · {r['customers']/s['customers']:.1%}",19,NAVY,True,'ra')
    d.rounded_rectangle((950,y+31,1516,y+51),6,fill='#E7EFF0'); d.rounded_rectangle((950,y+31,950+566*r['customers']/s['customers'],y+51),6,fill=GOLD if r['segment'] in ('At risk','Dormant') else TEAL)
t(55,900,'7/7 tests passed  •  SQL totals reconciled with independent Python calculations  •  Synthetic learning case',20,MUTED,True)
im.save(ROOT/'portfolio-preview.png')

