# Cups between clubs and matches of national teams, from ESPN: results after 90 minutes, bookmakers' prices from before kick-off, stadium,
# and the matches still to come. bazar.py learns from them how far apart the leagues are and how strong every national team is.
#   python3 kubok.py KUBOK.json ESPN.json [FIXTURES.json]   every morning: adds what was played since, puts the coming matches into the calendar
#   python3 kubok.py --tarix FIRST LAST OUT.json ESPN.json  whole years, about 1,000 requests and 3,000 prices a year (made bazar-start.json)
# A row: date, competition, home id, away id, home, away, goals h, goals a, log of the goals behind the prices h, a, place, match id
# (place: 0 at home, 1 neutral ground, 2 the home side plays its European home matches abroad, -1 in the away side's country)
import json,subprocess,sys,os,re,math,time,datetime as dt,concurrent.futures as cf
import numpy as np
from bazar import fair,goals,raw,wdl,newton,means,SU
SITE='https://site.api.espn.com/apis/site/v2/sports/soccer/';CORE='https://sports.core.api.espn.com/v2/sports/soccer/leagues/all/events/'
# espn.json holds what this file and the page (live.js) share: cup: ESPN's competition number -> [its short name, group, name on the page]; groups: u
# Europe, d one country, a other international, f friendly of clubs, n national teams, p their friendlies; teams: club number -> [league, club];
# nat: number of a national team -> its name; yer: what is needed to tell where a match is played (land: the countries of every league, say:
# other names of countries, always: played on neutral ground, two: also the semi-finals, own: the final is on a finalist's own ground)
J={};C={};NAT='np'
def use(f):J.update(json.load(open(f)));C.update({v[0]:v[1:] for v in J['cup'].values()})
def place(slug,stage,land,home,away,usual=None):
    """ESPN's own neutral flag is always "no", the stadium's country tells it. home and away: national teams by name, clubs by league or None
    for clubs outside our leagues; usual: the country where such a home club mostly plays"""
    g,Y=C[slug][0],J['yer'];stage=stage or ''
    if g in NAT:
        if not land:return 0
        n=Y['say'].get(land,land);return 0 if home in(n,land) else -1 if away in(n,land) else 1
    if slug in Y['always'] or stage=='final' and slug not in Y['own'] or slug in Y['two'] and stage.startswith('semifinal'):return 1
    if not land:return 0
    at=lambda l:land.split()[0] in Y['land'].get(l,[]);h=at(home) if home else not usual or land==usual
    return 0 if h else -1 if at(away) else 2 if g=='u' else 1
# ---- reading
def get(u,n=3):
    for i in range(n):
        p=subprocess.run(['curl','-s','--compressed','-m','40','-w','\n%{http_code}',u],capture_output=True,text=True).stdout;b,_,c=p.rpartition('\n')
        if c=='404':return {}
        if c=='200':
            try:return json.loads(b)
            except ValueError:pass
        time.sleep(1+i)
    return None
mins=lambda s:int(m.group(1)) if (m:=re.match(r'(\d+)',s or '')) else 0
def match(e,slug):
    'one match of a scoreboard'
    q=e['competitions'][0];t={z['homeAway']:z for z in q['competitors']}
    if 'home' not in t or 'away' not in t:return None
    h,a=t['home'],t['away'];ids=[h['team']['id'],a['team']['id']];s=e['status']['type'];v=q.get('venue') or e.get('venue') or {}
    x=dict(id=e['id'],d=e['date'],slug=slug,ids=ids,n=[z['team'].get('displayName') or '' for z in(h,a)],stage=(e.get('season') or {}).get('slug'),land=(v.get('address') or {}).get('country'),stad=v.get('fullName') or v.get('displayName') or '',ok=q.get('timeValid',True),state=s['state'],name=s['name'],s=None)
    if s['name']=='STATUS_FULL_TIME':x['s']=[int(float(z.get('score') or 0)) for z in(h,a)]
    elif s['name'] in('STATUS_FINAL_AET','STATUS_FINAL_PEN'):   # only the goals of the first 90 minutes; left empty when they cannot be told apart
        f=[int(float(z.get('score') or 0)) for z in(h,a)];g=[[ids.index(d['team']['id']),mins((d.get('clock') or {}).get('displayValue')),d.get('ownGoal')] for d in q.get('details',[]) if d.get('scoringPlay') and not d.get('shootout') and (d.get('team') or {}).get('id') in ids];n=lambda i:sum(z[0]==i for z in g)
        for z in g:
            if z[2] and n(z[0])>f[z[0]] and n(1-z[0])<f[1-z[0]]:z[0]=1-z[0]
        x['s']=[sum(z[0]==i and z[1]<=90 for z in g) for i in(0,1)] if [n(0),n(1)]==f and all(z[1] for z in g) else None
    x['end']=s['name'] in('STATUS_FULL_TIME','STATUS_FINAL_AET','STATUS_FINAL_PEN');return x
def board(k):
    slug,year=k;j=get(f'{SITE}{slug}/scoreboard?dates={year}&limit=1000');return k,None if j is None else [x for e in j.get('events',[]) if (x:=match(e,slug))]
# ---- prices: median of all bookmakers ESPN lists, without their margin. Left out: in-play prices (59, 200) and two that carry final scores (44, 46)
def dec(m):
    try:m=100. if str(m).upper()=='EVEN' else float(str(m).replace('+',''))
    except(TypeError,ValueError):return None
    return 1+m/100 if m>=100 else 1+100/-m if m<=-100 else None
def frac(s):
    try:a,b=s.split('/');return 1+float(a)/float(b)
    except(AttributeError,ValueError,ZeroDivisionError):return None
def prices(i):
    'chances home/draw/away and [line, chance of more goals than that], or None'
    j=get(f'{CORE}{i}/competitions/{i}/odds?limit=50')
    if j is None:return i,None
    W,U=[],[]
    for q in j.get('items',[]):
        k=str((q.get('provider') or {}).get('id'))
        if k in('59','200','44','46'):continue
        b=(q.get('bettingOdds') or {}).get('teamOdds')
        if k=='2000':
            if not b:continue
            z=lambda n:(b.get('preMatch'+n) or {}).get('value');w=[frac(z('FullTimeResult'+n)) for n in('Home','Draw','Away')];u=[frac(z('GoalLineOver')),frac(z('GoalLineUnder'))]
            try:l=float(z('OverUnderHandicap'))
            except(TypeError,ValueError):l=None
        else:w=[dec((q.get(n) or {}).get('moneyLine')) for n in('homeTeamOdds','drawOdds','awayTeamOdds')];l,u=q.get('overUnder'),[dec(q.get('overOdds')),dec(q.get('underOdds'))]
        if all(w) and 1<sum(1/v for v in w)<1.25:W.append(w)
        if l and l%1==.5 and l<7 and all(u) and 1<sum(1/v for v in u)<1.25:U.append((l,u))
    if not W:return i,[]
    p=np.median(fair(W),0);p/=p.sum()
    if not U:return i,[p.tolist(),None]
    L=[l for l,_ in U];l=2.5 if 2.5 in L else max(set(L),key=L.count);return i,[p.tolist(),[l,float(np.median([fair([u])[0,0] for m,u in U if m==l]))]]
def behind(P):
    'average goals behind the prices of many matches: chances and a goal line, any half line'
    out=[None]*len(P)
    for l in {p[1][0] if p[1] else 0 for p in P}:
        k=[i for i,p in enumerate(P) if (p[1][0] if p[1] else 0)==l];w=np.array([P[i][0] for i in k])
        if not l:a,b=goals(w)
        else:q=np.array([P[i][1][1] for i in k]);g=w[:,0]-w[:,2];a,b=means(newton(lambda s,z:(lambda T:(lambda r:np.stack([r[:,0]-r[:,2]-g,T[:,SU>l].sum(1)-q]))(wdl(T)))(raw(np.exp((s+z)/2),np.exp((s-z)/2))),np.full(len(k),.55+.35*(l-2.5)),.62*np.log(w[:,0]/w[:,2]),40))
        for i,x,y in zip(k,a,b):out[i]=[round(math.log(x),4),round(math.log(y),4)]
    return out
def rows(X,ids,usual):
    'finished matches -> rows, asking for the prices of each'
    code=lambda i:ids[i][0] if i in ids else None
    with cf.ThreadPoolExecutor(12) as ex:P=dict(ex.map(prices,[x['id'] for x in X]))
    late=[x for x in X if P[x['id']] is None];X=[x for x in X if P[x['id']] is not None];Q=[x for x in X if P[x['id']]];G=dict(zip([x['id'] for x in Q],behind([P[x['id']] for x in Q]))) if Q else {};R=[]
    for x in X:
        nat=C[x['slug']][0] in NAT;h,a=x['n'] if nat else map(code,x['ids']);R.append([x['d'][:10],x['slug'],*x['ids'],*x['n'],*(x['s'] or [None,None]),*(G.get(x['id']) or [None,None]),place(x['slug'],x['stage'],x['land'],h,a,usual.get(x['ids'][0])),x['id']])
    return R,late
def wanted(x,ids,seen):
    'clubs: both in our leagues, or a European cup; national teams: all'
    g=C[x['slug']][0];return g in NAT or g=='u' or all(i in ids for i in x['ids'])
def home_land(X,ids):
    'clubs of the European cups outside our leagues: the country where most of their home matches are played'
    H={};U={i for x in X if C[x['slug']][0]=='u' for i in x['ids'] if i not in ids}
    for x in X:
        if x['ids'][0] in U and x['land'] and x['stage']!='final' and C[x['slug']][0] not in NAT:H.setdefault(x['ids'][0],[]).append(x['land'])
    return {k:max(set(v),key=v.count) for k,v in H.items()}
def read(years):
    with cf.ThreadPoolExecutor(12) as ex:B=dict(ex.map(board,[(s,y) for s in C for y in years]))
    return B,{x['id']:x for v in B.values() for x in v or []}
if __name__=='__main__':
    if sys.argv[1]=='--tarix':
        use(sys.argv[5]);ids=J['teams'];B,E=read(range(int(sys.argv[2]),int(sys.argv[3])+1));X=[x for x in E.values() if x['end'] and wanted(x,ids,())];R,late=rows(X,ids,home_land(E.values(),ids));json.dump(sorted(R),open(sys.argv[4],'w'),ensure_ascii=False,separators=(',',':'))
        print('TARIX',len(E),'matches,',len(R),'rows,',sum(r[8] is not None for r in R),'with prices, not answered',sum(v is None for v in B.values()),len(late));sys.exit()
    F=sys.argv[1];O=json.load(open(F)) if os.path.exists(F) else {'m':[]};use(sys.argv[2]);ids=J['teams'];now=dt.datetime.now(dt.timezone.utc);iso=lambda d:d.strftime('%Y-%m-%dT%H:%MZ')
    years=sorted({now.year,(now-dt.timedelta(days=12)).year,(now+dt.timedelta(days=40)).year});B,E=read(years);no=[k for k,v in B.items() if v is None]
    if len(no)>8:print('KUBOK PROBLEM scoreboards not answered',len(no));sys.exit(4)
    have={r[11] for r in O['m']};last=max([r[0] for r in O['m']],default='2026-07-01');low=(dt.date.fromisoformat(last)-dt.timedelta(days=12)).isoformat();new=sorted((x for x in E.values() if x['end'] and x['id'] not in have and x['d'][:10]>=max(low,'2026-07-01') and wanted(x,ids,have)),key=lambda x:x['d'])   # the oldest first: 900 a day at most
    usual={**home_land(E.values(),ids),**O.get('land',{})};R,late=rows(new[:900],ids,usual);O['m']=sorted(O['m']+R);O['land']=dict(sorted(usual.items()));O['at']=iso(now);json.dump(O,open(F,'w'),ensure_ascii=False,separators=(',',':'))
    print('KUBOK OK',len(E),'matches read, new',len(R),'with prices',sum(r[8] is not None for r in R),'not answered',len(no)+len(late),'kept',len(O['m']))
    if len(sys.argv)>3:
        # the calendar, 40 days ahead: [EUR or INT, kick-off, home, away, hour not known yet, stadium, no prices, no goal line,
        # [competition, place, group]]. A club outside our leagues is written X/its number; the page leaves out those it has no rating for
        S=json.load(open(sys.argv[3]));N=[];code=lambda i:ids[i][0] if i in ids else None;club=lambda i:'/'.join(ids[i]) if i in ids else 'X/'+i
        for x in E.values():
            g,name=C[x['slug']]
            if x['state']!='pre' or g=='f' or not iso(now-dt.timedelta(hours=3))<=x['d']<=iso(now+dt.timedelta(days=40)) or re.search('POSTPONED|CANCEL|ABANDON|SUSPEND',x['name']):continue
            nat=g in NAT;known=[i in J['nat'] if nat else i in ids for i in x['ids']]
            if not all(known) and(g!='u' or not all(n and not re.search(r'winner|loser|tbd|\bto be\b|/',n,re.I) for n in x['n'])):continue
            h,w=x['n'] if nat else map(code,x['ids']);N.append(['INT' if nat else 'EUR',x['d'][:16]+':00Z',*(J['nat'][i] if nat else club(i) for i in x['ids']),int(not x['ok']),x['stad'],None,None,[name,place(x['slug'],x['stage'],x['land'],h,w,usual.get(x['ids'][0])),g]])
        S=[r for r in S if r[0] not in('EUR','INT')]+N;S.sort(key=lambda r:r[1]);open(sys.argv[3],'w').write('[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in S)+'\n]\n');print('CALENDAR cups',sum(r[0]=='EUR' for r in N),'national teams',sum(r[0]=='INT' for r in N))
