"""Render the implemented project architecture as a portfolio PNG (Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
im=Image.new('RGB',(1600,960),'#F4F7FA'); draw=ImageDraw.Draw(im)
fontdir=Path('C:/Windows/Fonts')
def font(size,bold=False):
    try: return ImageFont.truetype(str(fontdir/('segoeuib.ttf' if bold else 'segoeui.ttf')),size)
    except OSError: return ImageFont.truetype('DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf',size)
def txt(x,y,t,size=22,c='#183044',bold=False,anchor=None): draw.text((x,y),t,font=font(size,bold),fill=c,anchor=anchor)
def box(x,y,w,h,color='#FFFFFF',outline='#D6E0E8',radius=16): draw.rounded_rectangle((x,y,x+w,y+h),radius,fill=color,outline=outline,width=2)
def arrow(x1,y1,x2,y2,color='#73889D'):
    draw.line((x1,y1,x2,y2),fill=color,width=4)
    if x2>x1: draw.polygon([(x2,y2),(x2-13,y2-8),(x2-13,y2+8)],fill=color)
    elif x2<x1: draw.polygon([(x2,y2),(x2+13,y2-8),(x2+13,y2+8)],fill=color)
    elif y2>y1: draw.polygon([(x2,y2),(x2-8,y2-13),(x2+8,y2-13)],fill=color)
    else: draw.polygon([(x2,y2),(x2-8,y2+13),(x2+8,y2+13)],fill=color)

draw.rectangle((0,0,1600,154),fill='#153347')
txt(56,28,'RETAIL DATA WAREHOUSE',48,'white',True)
txt(60,96,'Python ETL  /  PostgreSQL  /  Modelo dimensional',24,'#BAD5E0')
txt(1540,33,'PORTFOLIO CASE',17,'#BAE6D4',True,'ra');txt(1540,63,'Synthetic ERP + CRM',21,'white',False,'ra')
txt(55,185,'01  Data pipeline',28,'#183044',True)
stages=[(55,'SOURCE','#72879A','ERP & CRM','Orders · Products\nCustomers · CSV'),(435,'BRONZE','#A16B42','Raw records','JSONB payload\nRun + source + row'),(815,'SILVER','#527687','Validated data','Typed records\nDeduplication · FK checks'),(1195,'GOLD','#1B785C','Star schema','Fact sales\n3 dimensions · SQL views')]
for x,tag,col,title,lines in stages:
    box(x,235,350,204);draw.rounded_rectangle((x+18,253,x+140,285),9,fill=col);txt(x+30,259,tag,18,'white',True)
    txt(x+18,303,title,29,'#153347',True);txt(x+18,354,lines,22,'#42576A')
for x in [405,785,1165]: arrow(x,337,x+30,337)
box(435,465,1110,68,'#EDF4F6','#B7D3DC');txt(460,484,'AUDIT',24,'#155D70',True);txt(575,487,'Batch ID  ·  Row counts  ·  Rejection reasons  ·  Transactional reconciliation',22,'#24475B')
arrow(610,439,610,465);arrow(990,439,990,465);arrow(1370,439,1370,465)
txt(55,568,'02  Warehouse star schema',28,'#183044',True)
box(55,620,350,82);txt(76,637,'dim_date',24,'#153347',True);txt(76,670,'date_key (PK) · full_date',18,'#42576A')
box(55,722,350,82);txt(76,738,'dim_customer',24,'#153347',True);txt(76,771,'customer_key (PK) · segment',18,'#42576A')
box(55,824,350,82);txt(76,840,'dim_product',24,'#153347',True);txt(76,873,'product_key (PK) · category',18,'#42576A')
box(465,639,520,248,'#E1F3ED','#80B9A5');txt(490,657,'fact_sales',32,'#195841',True);txt(490,707,'Grain: one order line',23,'#195841',True);txt(490,752,'PK: order_id + line_id\nFK: date, customer, product\nNet sales · COGS · Gross profit',22,'#24475B')
for cy in [661,763,865]: arrow(405,cy,465,cy,'#4D8B79')
box(1045,620,500,286,'#FFFFFF','#D6E0E8');txt(1070,642,'VALIDATION  /  PYTHON DRY RUN',22,'#183044',True)
for y,label,value in [(699,'Source order rows','1,004'),(748,'Accepted order lines','1,000'),(797,'Rejected order rows','4'),(846,'Unit tests passed','5 / 5')]:
    txt(1070,y,label,22,'#42576A');txt(1515,y,value,28,'#1B785C',True,'ra')
txt(55,926,'Simulated data · AI-assisted learning case · PostgreSQL execution pending live database availability',18,'#60788C')
im.save(ROOT/'architecture.png')

