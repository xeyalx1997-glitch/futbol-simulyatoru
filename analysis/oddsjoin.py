import csv,json,datetime as dt
ID=json.load(open('web/espn.json'))['teams'];O={}
def f(x):
    try:v=float(x);return v if v>1 else None
    except Exception:return None
def pd(s):
    for F in('%Y-%m-%d','%d/%m/%Y','%d/%m/%y'):
        try:return dt.datetime.strptime(s[:10],F).date()
        except Exception:pass
def put(l,d,h,a,o,ou):
    if d and d.year>=2023 and all(o):O[(l,d,h,a)]=(o,ou)
for x in csv.DictReader(open('data/matches.csv')):
    put(x['Division'],pd(x['MatchDate']),x['HomeTeam'],x['AwayTeam'],[f(x['OddHome']),f(x['OddDraw']),f(x['OddAway'])],[f(x.get('Over25')),f(x.get('Under25'))])
MX={'ARG':'ARG','BRA':'BRA','MEX':'MEX','USA':'USA'}
for l,c in MX.items():
    for x in csv.DictReader(open(f'data/fd/{c}.csv',encoding='utf-8-sig',errors='ignore')):
        put(l,pd(x['Date']),x['Home'],x['Away'],[f(x.get('AvgCH')) or f(x.get('AvgH')),f(x.get('AvgCD')) or f(x.get('AvgD')),f(x.get('AvgCA')) or f(x.get('AvgA'))],[None,None])
idx={}
for (l,d,h,a),v in O.items():idx.setdefault((l,h,a),[]).append((d,v))
def find(ids,date):
    x,y=ID.get(ids[0]),ID.get(ids[1])
    if not x or not y:return
    d=dt.date.fromisoformat(date[:10])
    for L in {x[0],y[0],{'E1':'E0','E0':'E1'}.get(x[0],x[0])}:
        for q,v in idx.get((L,x[1],y[1]),[]):
            if abs((q-d).days)<=1:return v
