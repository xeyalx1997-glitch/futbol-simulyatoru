import subprocess,json,re,datetime as dt,concurrent.futures as cf,time,os,sys
B='https://site.api.espn.com/apis/site/v2/sports/soccer/';t0=time.time()
def get(u):
    r=subprocess.run(['curl','-s','--compressed','-m','15',B+u],capture_output=True)
    try:return json.loads(r.stdout)
    except Exception:return None
LG='eng.1 esp.1 ita.1 ger.1 fra.1 ned.1 por.1 mex.1 usa.1 bra.1 eng.2 arg.1'.split()
ds=[];d=dt.date(2026,12,21)
while len(ds)<620:
    if d.weekday() in(5,6,0,4):ds.append(d.strftime('%Y%m%d'))
    d-=dt.timedelta(1)
try:ids=json.load(open('ids2.json'))
except Exception:
    js=[(l,x) for x in ds for l in LG]
    def sb(a):
        o=get(f'{a[0]}/scoreboard?dates={a[1]}') or {};return[(e['id'],a[0]) for e in o.get('events',[]) if e['status']['type'].get('completed')]
    with cf.ThreadPoolExecutor(16) as p:ids=sorted({x for r in p.map(sb,js) for x in r})
    json.dump(ids,open('ids2.json','w'))
print(len(ids),round(time.time()-t0))
m=lambda s:re.match(r"(\d+)'(?:\+(\d+))?",s or '')
def zone(t):
    t=t.lower();z=('P' if 'penalty' in t or 'from the spot' in t else 'S' if 'six yard' in t or 'very close range' in t else 'C' if 'centre of the box' in t or 'center of the box' in t else 'A' if 'difficult angle' in t else 'O' if 'outside the box' in t or 'yards' in t or 'long range' in t else 'B' if 'side of the box' in t else '?')
    return z+('h' if 'header' in t else 'f')+('x' if 'post' in t or 'bar' in t.split() or 'crossbar' in t else '')+('c' if 'fast break' in t else '')
def one(a):
    f=f'h2/{a[0]}.json'
    if os.path.exists(f):return
    d=get(f'all/summary?event={a[0]}')
    if not d or 'boxscore' not in d:return
    T=[c for c in d['header']['competitions'][0]['competitors']];T.sort(key=lambda c:c['homeAway']!='home')
    n=[c['team']['displayName'] for c in T];ev=[]
    for c in d.get('commentary',[]):
        p=c.get('play')
        if not p or not p.get('team'):continue
        t=p['team'].get('displayName')
        if t in n:ev.append([p['type']['type'],n.index(t),p['period']['number'],p['clock'].get('displayValue'),zone(c.get('text',''))] if p['type']['type'].startswith(('shot','goal','penalty','own')) else [p['type']['type'],n.index(t),p['period']['number'],p['clock'].get('displayValue')])
    o=(d.get('pickcenter') or [{}])[0]
    json.dump(dict(l=a[1],date=d['header']['competitions'][0]['date'],n=n,s=[c.get('score') for c in T],ev=ev,sb=[{x['name']:x.get('displayValue') for x in t.get('statistics',[])} for t in d['boxscore'].get('teams',[])],ko=[o.get('homeTeamOdds',{}).get('moneyLine'),o.get('drawOdds',{}).get('moneyLine'),o.get('awayTeamOdds',{}).get('moneyLine'),o.get('overUnder'),o.get('overOdds'),o.get('underOdds')],id=[c['team']['id'] for c in T]),open(f,'w'))
with cf.ThreadPoolExecutor(16) as p:list(p.map(one,ids))
print(len(os.listdir('h2')),round(time.time()-t0))
