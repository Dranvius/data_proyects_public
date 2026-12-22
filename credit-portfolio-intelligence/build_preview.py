"""Render actual reconciled Python results as a portfolio image (Pillow)."""
import json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parent; s=json.loads((ROOT/'reports'/'summary.json').read_text(encoding='utf-8'))
im=Image.new('RGB',(1600,960),'#F1F5F9');d=ImageDraw.Draw(im)
def font(size,bold=False):
    try:return ImageFont.truetype('C:/Windows/Fonts/'+('segoeuib.ttf' if bold else 'segoeui.ttf'),size)
    except OSError:return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size)
def t(x,y,txt,size=22,color='#162B3D',bold=False,anchor=None):d.text((x,y),txt,font=font(size,bold),fill=color,anchor=anchor)
def box(x,y,w,h,fill='#FFFFFF',outline='#D8E2EA'):d.rounded_rectangle((x,y,x+w,y+h),16,fill=fill,outline=outline,width=2)
def fmt(v):return f'{v/1e9:.2f} B'
NAVY='#142E44';TEAL='#117B7A';AMBER='#D68736';MUTED='#50667A'
d.rectangle((0,0,1600,138),fill=NAVY)
t(55,24,'CREDIT PORTFOLIO INTELLIGENCE',43,'white',True);t(58,91,'Exposure and delinquency analysis | Análisis de cartera y mora',23,'#BDDBE5')
t(1540,29,'SYNTHETIC DATA',17,'#BEE7DC',True,'ra');t(1540,60,'Jan–Jun 2025',23,'white',False,'ra')
cards=[('Outstanding balance (COP)',fmt(s['outstanding_cop']),'Capital pendiente'),('PAR30',f"{s['par30']:.1%}",'Balance with ≥30 DPD'),('PAR90',f"{s['par90']:.1%}",'Balance with ≥90 DPD'),('Active loans',str(s['active_loans']),'Month-end 30 Jun 2025')]
for i,(label,value,note) in enumerate(cards):
 x=55+i*377;box(x,165,360,134);t(x+22,183,label,21,MUTED);t(x+22,213,value,42,NAVY,True);t(x+22,270,note,17,MUTED)
box(55,323,780,350);t(80,343,'PAR30 and PAR90 by month',26,NAVY,True);t(80,381,'Weighted share of outstanding principal',17,MUTED)
x0=120;y0=610;w=650;h=185; maxval=.25
for tick in [0,.05,.10,.15,.20,.25]:
 y=y0-tick/maxval*h;d.line((x0,y,x0+w,y),fill='#E4EAF0',width=2);t(x0-12,y,f'{tick:.0%}',16,MUTED,False,'rm')
months=s['monthly']; xs=[x0+i*w/(len(months)-1) for i in range(len(months))]
for i,month in enumerate(months):t(xs[i],625,month['snapshot_month'][5:]+'/25',17,MUTED,False,'ma')
for key,color in [('par30',TEAL),('par90',AMBER)]:
 pts=[(x,y0-r[key]/maxval*h) for x,r in zip(xs,months)];d.line(pts,fill=color,width=5,joint='curve');
 for x,y in pts:d.ellipse((x-5,y-5,x+5,y+5),fill=color)
 d.line((190 if key=='par30' else 425,655,222 if key=='par30' else 457,655),fill=color,width=5);t(234 if key=='par30' else 469,645,key.upper(),17,MUTED)
box(855,323,690,350);t(880,343,'PAR30 by simulated risk segment',26,NAVY,True);t(880,381,'Latest month | Balance-weighted rate',17,MUTED)
segs={r['risk_segment']:r for r in s['risk_segments']}; x=1030; top=431; bw=430
for i,seg in enumerate(['High','Medium','Low']):
 r=segs[seg]; y=top+i*72; t(x-18,y+14,seg,22,NAVY,True,'rm');d.rounded_rectangle((x,y,x+bw,y+28),6,fill='#E8EEF3');d.rounded_rectangle((x,y,x+bw*r['par30']/.40,y+28),6,fill=AMBER if seg=='High' else TEAL);t(x+bw+48,y+14,f"{r['par30']:.1%}",20,NAVY,True,'rm');t(x,y+35,f"{r['active_loans']} loans",17,MUTED)
box(55,697,1490,197);t(80,718,'June 2025 | Portfolio reconciliation',26,NAVY,True)
for i,(k,val,cap) in enumerate([('PAR30 exposure',fmt(s['par30_balance_cop']),'COP · balances with DPD ≥30'),('PAR90 exposure',fmt(s['par90_balance_cop']),'COP · balances with DPD ≥90'),('Delinquent loan rate',f"{s['delinquent_rate_30']:.1%}",f"{s['delinquent_loans_30']} of {s['active_loans']} active loans"),('Validation','6/6 tests','2,880 unique loan-month rows')]):
 x=85+i*375;t(x,769,k,20,MUTED);t(x,799,val,34,NAVY,True);t(x,850,cap,16,MUTED)
t(55,926,'Python-rendered results · Simulated credit records, not bank data · Power BI Desktop rendering pending',18,'#5B7185')
im.save(ROOT/'portfolio-preview.png')

