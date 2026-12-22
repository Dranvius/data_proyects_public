"""Generate a source-controlled Power BI project (PBIP/PBIR/TMSL).

The synthetic CSV is embedded in Power Query, making refresh independent of local paths.
Power BI Desktop is required for runtime validation and Save As PBIX.
"""
import base64, csv, json, uuid
from pathlib import Path

ROOT=Path(__file__).resolve().parent
P=ROOT/'powerbi'
MODEL=P/'Retail.SemanticModel'
REPORT=P/'Retail.Report'
DEF=REPORT/'definition'
S='https://developer.microsoft.com/json-schemas/fabric/'
R=S+'item/report/definition/'
def save(path, obj):
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
def uid(name): return str(uuid.uuid5(uuid.NAMESPACE_URL,'retail-learning:'+name))
def col(name,type_,fmt=None):
    d={'name':name,'dataType':type_,'sourceColumn':name,'summarizeBy':'none','lineageTag':uid('col:'+name)}
    if fmt: d['formatString']=fmt
    return d
def measure(name,expression,fmt):
    return {'name':name,'expression':expression,'formatString':fmt,'lineageTag':uid('measure:'+name)}

blob=base64.b64encode((ROOT/'data'/'sales.csv').read_bytes()).decode('ascii')
with (ROOT/'data'/'sales.csv').open(encoding='utf-8') as f: headers=next(csv.reader(f))
ints={'order_id','product_id','quantity','unit_price','unit_cost','discount_pct','net_sales','cogs','profit'}
cols=[col(h,'int64' if h in ints else 'dateTime' if h=='order_date' else 'string','yyyy-MM-dd' if h=='order_date' else None) for h in headers]
type_pairs=', '.join('{"'+h+'", '+('Int64.Type' if h in ints else 'type date' if h=='order_date' else 'type text')+'}' for h in headers)
m=[f'let Source = Csv.Document(Binary.FromText("{blob}", BinaryEncoding.Base64), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),', 'Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),', f'Typed = Table.TransformColumnTypes(Headers, {{{type_pairs}}}, "en-US")', 'in Typed']
currency='"COP "#,0'; count='#,0'; percent='0.0%'
measures=[measure('Net Sales','SUM(Sales[net_sales])',currency),measure('Total COGS','SUM(Sales[cogs])',currency),measure('Gross Profit','[Net Sales] - [Total COGS]',currency),measure('Gross Margin %','DIVIDE([Gross Profit], [Net Sales])',percent),measure('Orders','DISTINCTCOUNT(Sales[order_id])',count),measure('Units','SUM(Sales[quantity])',count),measure('Average Order Value','DIVIDE([Net Sales], [Orders])',currency),measure('Prior Month Sales','CALCULATE([Net Sales], DATEADD(Calendar[Date], -1, MONTH))',currency),measure('MoM Sales %','DIVIDE([Net Sales] - [Prior Month Sales], [Prior Month Sales])',percent)]
assert not ({c['name'].casefold() for c in cols} & {m['name'].casefold() for m in measures}), 'Measure name conflicts with a column'
calendar_m=['let Dates = List.Dates(#date(2025, 1, 1), 365, #duration(1,0,0,0)),','Calendar = Table.FromList(Dates, Splitter.SplitByNothing(), {"Date"}),','Typed = Table.TransformColumnTypes(Calendar, {{"Date", type date}}),','Month = Table.AddColumn(Typed, "Year Month", each Date.ToText([Date], "yyyy-MM"), type text)','in Month']
calendar_cols=[col('Date','dateTime','yyyy-MM-dd'),col('Year Month','string')];calendar_cols[0]['isKey']=True
model={'name':'Retail','compatibilityLevel':1567,'model':{'culture':'en-US','sourceQueryCulture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':[{'name':'Sales','lineageTag':uid('sales'),'columns':cols,'measures':measures,'partitions':[{'name':'Sales','mode':'import','source':{'type':'m','expression':m}}]},{'name':'Calendar','lineageTag':uid('calendar'),'dataCategory':'Time','columns':calendar_cols,'partitions':[{'name':'Calendar','mode':'import','source':{'type':'m','expression':calendar_m}}]}],'relationships':[{'name':uid('rel:date'),'fromTable':'Sales','fromColumn':'order_date','toTable':'Calendar','toColumn':'Date','crossFilteringBehavior':'oneDirection'}],'annotations':[{'name':'PBI_QueryOrder','value':'["Sales","Calendar"]'},{'name':'__PBI_TimeIntelligenceEnabled','value':'0'}]}}
save(P/'Retail.pbip',{'$schema':S+'pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':'Retail.Report'}}],'settings':{'enableAutoRecovery':True}})
save(MODEL/'definition.pbism',{'$schema':S+'item/semanticModel/definitionProperties/1.0.0/schema.json','version':'1.0','settings':{'qnaEnabled':False}})
save(MODEL/'model.bim',model)
save(REPORT/'definition.pbir',{'$schema':S+'item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../Retail.SemanticModel'}}})
save(DEF/'version.json',{'$schema':R+'versionMetadata/1.0.0/schema.json','version':'2.0.0'})
save(DEF/'report.json',{'$schema':R+'report/3.0.0/schema.json','themeCollection':{}})
pages=['executive','discounts']
save(DEF/'pages/pages.json',{'$schema':R+'pagesMetadata/1.0.0/schema.json','pageOrder':pages,'activePageName':pages[0]})
def page(name,label):
    save(DEF/'pages'/name/'page.json',{'$schema':R+'page/2.0.0/schema.json','name':name,'displayName':label,'displayOption':'FitToPage','width':1280,'height':720})
def field(table,name,kind='Column'):
    return {'field':{kind:{'Expression':{'SourceRef':{'Entity':table}},'Property':name}},'queryRef':f'{table}.{name}','nativeQueryRef':name,'active':True}
def M(name): return field('Sales',name,'Measure')
def C(name,table='Sales'): return field(table,name)
def visual(page,name,kind,x,y,w,h,roles,title,z):
    projections={role:{'projections':values} for role,values in roles.items()}
    save(DEF/'pages'/page/'visuals'/name/'visual.json',{'$schema':R+'visualContainer/2.4.0/schema.json','name':name,'position':{'x':x,'y':y,'z':z,'height':h,'width':w,'tabOrder':z},'visual':{'visualType':kind,'query':{'queryState':projections},'visualContainerObjects':{'title':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'text':{'expr':{'Literal':{'Value':"'"+title+"'"}}}}}]},'drillFilterOtherVisuals':True}})
page('executive','Retail sales | Synthetic 2025');page('discounts','Discount analysis | Synthetic data')
for i,label in enumerate(['Net Sales','Gross Profit','Gross Margin %','Orders']): visual('executive',f'kpi{i+1}','cardVisual',20+i*315,18,300,105,{'Data':[M(label)]},label,i+1)
for i,(name,table) in enumerate([('Year Month','Calendar'),('region','Sales'),('channel','Sales'),('category','Sales')]): visual('executive',f'filter{i+1}','slicer',20+i*315,136,300,85,{'Values':[C(name,table)]},name,10+i)
visual('executive','trend','lineChart',20,235,735,235,{'Category':[C('Year Month','Calendar')],'Y':[M('Net Sales'),M('Gross Profit')]},'Monthly revenue and gross profit (COP)',30)
visual('executive','category','clusteredBarChart',770,235,485,235,{'Category':[C('category')],'Y':[M('Net Sales'),M('Gross Profit')]},'Category performance (COP)',31)
visual('executive','region','clusteredBarChart',20,482,480,220,{'Category':[C('region')],'Y':[M('Gross Profit')]},'Gross profit by region (COP)',32)
visual('executive','products','tableEx',515,482,740,220,{'Values':[C('product'),M('Net Sales'),M('Gross Profit'),M('Gross Margin %')]},'Product results',33)
visual('discounts','margin','clusteredColumnChart',20,20,775,390,{'Category':[C('discount_pct')],'Y':[M('Gross Margin %')]},'Weighted margin by discount %',1)
visual('discounts','discount_detail','tableEx',810,20,450,390,{'Values':[C('discount_pct'),M('Orders'),M('Net Sales'),M('Gross Margin %')]},'Discount comparison',2)
visual('discounts','channel','clusteredBarChart',20,425,775,275,{'Category':[C('channel')],'Y':[M('Net Sales'),M('Gross Profit')]},'Channel revenue and profit (COP)',3)
visual('discounts','category_filter','slicer',810,425,450,100,{'Values':[C('category')]},'Category',4)

# Structural validation: every report page and projection resolves to a declared column/measure.
lookup={t['name']:{'Column':{c['name'] for c in t['columns']},'Measure':{m['name'] for m in t.get('measures',[])}} for t in model['model']['tables']}
for path in DEF.glob('pages/*/visuals/*/visual.json'):
    obj=json.loads(path.read_text(encoding='utf-8')); pos=obj['position']; assert pos['x']+pos['width']<=1280 and pos['y']+pos['height']<=720
    for role in obj['visual']['query']['queryState'].values():
        for project in role['projections']:
            kind, expr=next(iter(project['field'].items())); table=expr['Expression']['SourceRef']['Entity']; assert expr['Property'] in lookup[table][kind]
print('PBIP generated: 2 pages, 16 visuals; field bindings and bounds validated. Desktop runtime test pending.')
