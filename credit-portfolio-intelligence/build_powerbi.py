"""Generate the editable Power BI PBIP/PBIR source; Desktop runtime test still required."""
import base64,csv,json,uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parent; P=ROOT/'powerbi'; MODEL=P/'CreditPortfolio.SemanticModel'; REPORT=P/'CreditPortfolio.Report'; DEF=REPORT/'definition'
S='https://developer.microsoft.com/json-schemas/fabric/'; R=S+'item/report/definition/'
def save(path,obj):
    path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def id_(name):return str(uuid.uuid5(uuid.NAMESPACE_URL,'credit-case:'+name))
def col(name,type_):return {'name':name,'dataType':type_,'sourceColumn':name,'summarizeBy':'none','lineageTag':id_(name)}
raw=ROOT/'data'/'loan_snapshots.csv'; blob=base64.b64encode(raw.read_bytes()).decode('ascii')
with raw.open(encoding='utf-8') as f:headers=next(csv.reader(f))
numeric={'term_months','original_principal','outstanding_balance','days_past_due'};dates={'snapshot_date','origination_date'}
cols=[col(h,'int64' if h in numeric else 'dateTime' if h in dates else 'string') for h in headers]
types=', '.join('{"'+h+'", '+('Int64.Type' if h in numeric else 'type date' if h in dates else 'type text')+'}' for h in headers)
m=[f'let Source = Csv.Document(Binary.FromText("{blob}", BinaryEncoding.Base64), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),',f'Typed = Table.TransformColumnTypes(Headers, {{{types}}}, "en-US")','in Typed']
def measure(name,expression,fmt):return {'name':name,'expression':expression,'formatString':fmt,'lineageTag':id_('measure:'+name)}
currency='"COP "#,0'; percent='0.0%'; count='#,0'
latest='VAR Cutoff = CALCULATE(MAX(Snapshots[snapshot_date]), REMOVEFILTERS(Snapshots[dpd_bucket]), REMOVEFILTERS(Snapshots[loan_id])) RETURN '
def at_latest(expr,condition=''):return latest+f'CALCULATE({expr}, KEEPFILTERS(Snapshots[snapshot_date] = Cutoff){condition})'
measures=[measure('Outstanding Balance',at_latest('SUM(Snapshots[outstanding_balance])'),currency),measure('PAR30 Balance',at_latest('SUM(Snapshots[outstanding_balance])',', KEEPFILTERS(Snapshots[days_past_due] >= 30)'),currency),measure('PAR90 Balance',at_latest('SUM(Snapshots[outstanding_balance])',', KEEPFILTERS(Snapshots[days_past_due] >= 90)'),currency),measure('PAR30 %','DIVIDE([PAR30 Balance], [Outstanding Balance])',percent),measure('PAR90 %','DIVIDE([PAR90 Balance], [Outstanding Balance])',percent),measure('Active Loans',at_latest('DISTINCTCOUNT(Snapshots[loan_id])',', KEEPFILTERS(Snapshots[outstanding_balance] > 0)'),count),measure('Delinquent Loans 30+',at_latest('DISTINCTCOUNT(Snapshots[loan_id])',', KEEPFILTERS(Snapshots[outstanding_balance] > 0), KEEPFILTERS(Snapshots[days_past_due] >= 30)'),count),measure('Delinquent Loan Rate','DIVIDE([Delinquent Loans 30+], [Active Loans])',percent)]
model={'name':'CreditPortfolio','compatibilityLevel':1567,'model':{'culture':'en-US','sourceQueryCulture':'en-US','defaultPowerBIDataSourceVersion':'powerBI_V3','tables':[{'name':'Snapshots','lineageTag':id_('table'),'columns':cols,'measures':measures,'partitions':[{'name':'Snapshots','mode':'import','source':{'type':'m','expression':m}}]}],'annotations':[{'name':'PBI_QueryOrder','value':'["Snapshots"]'},{'name':'__PBI_TimeIntelligenceEnabled','value':'0'}]}}
save(P/'CreditPortfolio.pbip',{'$schema':S+'pbip/pbipProperties/1.0.0/schema.json','version':'1.0','artifacts':[{'report':{'path':'CreditPortfolio.Report'}}],'settings':{'enableAutoRecovery':True}})
save(MODEL/'definition.pbism',{'$schema':S+'item/semanticModel/definitionProperties/1.0.0/schema.json','version':'1.0','settings':{'qnaEnabled':False}});save(MODEL/'model.bim',model)
save(REPORT/'definition.pbir',{'$schema':S+'item/report/definitionProperties/2.0.0/schema.json','version':'4.0','datasetReference':{'byPath':{'path':'../CreditPortfolio.SemanticModel'}}})
save(DEF/'version.json',{'$schema':R+'versionMetadata/1.0.0/schema.json','version':'2.0.0'});save(DEF/'report.json',{'$schema':R+'report/3.0.0/schema.json','themeCollection':{}})
pages=['overview','segment'];save(DEF/'pages/pages.json',{'$schema':R+'pagesMetadata/1.0.0/schema.json','pageOrder':pages,'activePageName':pages[0]})
for name,display in [('overview','Portfolio overview | Synthetic 2025'),('segment','Exposure & segmentation | Synthetic')]:save(DEF/'pages'/name/'page.json',{'$schema':R+'page/2.0.0/schema.json','name':name,'displayName':display,'displayOption':'FitToPage','width':1280,'height':720})
def field(name,kind):return {'field':{kind:{'Expression':{'SourceRef':{'Entity':'Snapshots'}},'Property':name}},'queryRef':'Snapshots.'+name,'nativeQueryRef':name,'active':True}
def M(n):return field(n,'Measure')
def C(n):return field(n,'Column')
def v(page,name,kind,x,y,w,h,roles,title,z):
    save(DEF/'pages'/page/'visuals'/name/'visual.json',{'$schema':R+'visualContainer/2.4.0/schema.json','name':name,'position':{'x':x,'y':y,'width':w,'height':h,'z':z,'tabOrder':z},'visual':{'visualType':kind,'query':{'queryState':{role:{'projections':values} for role,values in roles.items()}},'visualContainerObjects':{'title':[{'properties':{'show':{'expr':{'Literal':{'Value':'true'}}},'text':{'expr':{'Literal':{'Value':"'"+title+"'"}}}}}]},'drillFilterOtherVisuals':True}})
for i,n in enumerate(['Outstanding Balance','PAR30 %','PAR90 %','Active Loans']):v('overview',f'kpi{i}','cardVisual',20+315*i,18,300,105,{'Data':[M(n)]},n+' | Latest visible month',i)
for i,n in enumerate(['product','region','risk_segment']):v('overview',f'filter{i}','slicer',20+415*i,135,400,85,{'Values':[C(n)]},n,10+i)
v('overview','trend','lineChart',20,235,740,235,{'Category':[C('snapshot_month')],'Y':[M('Outstanding Balance'),M('PAR30 Balance')]},'Month-end outstanding and PAR30 exposure (COP)',30)
v('overview','rate','lineChart',775,235,485,235,{'Category':[C('snapshot_month')],'Y':[M('PAR30 %'),M('PAR90 %')]},'PAR30 and PAR90 by month',31)
v('overview','bucket','clusteredBarChart',20,482,600,220,{'Category':[C('dpd_bucket')],'Y':[M('Outstanding Balance')]},'Outstanding by DPD bucket | Latest month',32)
v('overview','product','tableEx',635,482,625,220,{'Values':[C('product'),M('Outstanding Balance'),M('PAR30 Balance'),M('PAR30 %')]},'Product exposure | Latest month',33)
for i,n in enumerate(['snapshot_month','product','region','risk_segment']):v('segment',f'filter{i}','slicer',20+315*i,15,300,90,{'Values':[C(n)]},n,i)
v('segment','segment_exposure','clusteredBarChart',20,125,605,270,{'Category':[C('risk_segment')],'Y':[M('Outstanding Balance'),M('PAR30 Balance')]},'Exposure by simulated risk segment (COP)',10)
v('segment','segment_rate','clusteredColumnChart',640,125,620,270,{'Category':[C('risk_segment')],'Y':[M('PAR30 %'),M('Delinquent Loan Rate')]},'Balance versus loan-count delinquency rate',11)
v('segment','region','tableEx',20,410,600,290,{'Values':[C('region'),M('Active Loans'),M('Outstanding Balance'),M('PAR30 %')]},'Regional comparison | Latest filtered month',12)
v('segment','loans','tableEx',635,410,625,290,{'Values':[C('loan_id'),M('Outstanding Balance'),M('PAR30 Balance'),C('risk_segment')]},'Loan-level detail | Latest filtered month',13)
lookup={'Column':{x['name'] for x in cols},'Measure':{x['name'] for x in measures}}
for path in DEF.glob('pages/*/visuals/*/visual.json'):
    obj=json.loads(path.read_text(encoding='utf-8'));p=obj['position'];assert p['x']+p['width']<=1280 and p['y']+p['height']<=720
    for role in obj['visual']['query']['queryState'].values():
        for projection in role['projections']:
            kind,expr=next(iter(projection['field'].items()));assert expr['Property'] in lookup[kind]
P.mkdir(exist_ok=True);(P/'Measures.dax').write_text('\n\n'.join(f"{m['name']} = {m['expression']}" for m in measures)+'\n',encoding='utf-8')
print('Generated PBIP: two pages; 19 visuals validated for field bindings and layout bounds. Desktop runtime pending.')

