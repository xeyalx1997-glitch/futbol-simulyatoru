# Second pre-match model, built only from match results worldwide (no odds). Usage, after run.sh in the same folder:
#   python3 yeni.py CACHE_DIR OUT.json [WORLD.json]
# Results are kept one small file per day in CACHE_DIR; only missing and recent days are downloaded.
# Goals ~ Poisson: league level + home advantage + attack(team) - defence(opponent). A team is shrunk to its league's level,
# leagues are linked by cup games, newer games weigh more (half-life 150 days). How strong a team is (attack+defence) is learned
# faster than whether its games have many goals (attack-defence), because a few high-scoring games say little about the next one.
# A competition is known by its ids, never by its name: "Premier Lig" is the name of 29 countries' leagues.
# Walk-forward tests: analysis/muqayise.md, analysis/arasdirma.md
import sys,os,json,time,collections,subprocess,datetime as dt,concurrent.futures as cf
import numpy as np
from scipy.optimize import minimize
from model import load,CTRY
CACHE,OUT=sys.argv[1:3];DAYS=334;HALF,RS,RG,RL,RK,RV=150,6.,40.,1.5,20.,60.;os.makedirs(CACHE,exist_ok=True)
URL='https://apivx.misli.az/api/web/v1/statistics/sport/SOCCER/matches/old?fromdate=%d'
now=dt.datetime.now(dt.timezone.utc);end=now.date();BEG=time.time()
score=lambda t:(lambda s:s.get('REGULAR',s.get('FINAL_SCORE',s.get('CURRENT'))))(t.get('scores') or {})
def grab(k):
    d=end-dt.timedelta(days=k);f=f'{CACHE}/{d}.json'
    if k>4 and os.path.exists(f):return 0
    if time.time()-BEG>480:return 1   # a slow source must not use up the whole job: what is here is kept, the next run goes on
    t=dt.datetime(d.year,d.month,d.day,tzinfo=dt.timezone.utc)
    for _ in range(3):
        r=subprocess.run(['curl','-sf','--compressed','-m','30','-H','X-Domain-Type: MISLI','-H','channel-type: WEB',URL%(t.timestamp()*1000)],capture_output=True)
        try:J=json.loads(r.stdout)['data']['data'];break
        except Exception:J=None
    if J is None:return 1
    o=[]
    for m in J:
        h,a=m['homeTeam'],m['awayTeam'];x,y=score(h),score(a);s=m.get('status')
        if x is None or y is None or not(s=='ENDED' or s in('FINISHED_AFTER_PENALTIES','FINISHED_AFTER_EXTRA_TIME') and 'REGULAR' in h['scores']):continue
        q=m.get('season') or {};o.append([m['id'],round(m['date']/864e5,3),h['id'],a['id'],x,y,q.get('id') or q.get('name') or '?',(m.get('tournament') or {}).get('id') or 0])
    json.dump(o,open(f,'w'),ensure_ascii=False,separators=(',',':'));return 0
with cf.ThreadPoolExecutor(4) as p:bad=sum(p.map(grab,range(DAYS+1)))
if bad>5:sys.exit(f'YENI PROBLEM {bad} days not downloaded')
G={}
for k in range(DAYS+1):
    f=f'{CACHE}/{end-dt.timedelta(days=k)}.json'
    if os.path.exists(f):
        for g in json.load(open(f)):G[g[0]]=g[1:]
G=sorted(G.values());T0=now.timestamp()/86400
if len(G)<60000:sys.exit(f'YENI PROBLEM only {len(G)} results')
# one competition = all season ids and tournament ids seen together (about half of the rows have no tournament id)
P={}
def top(x):
    P.setdefault(x,x)
    while P[x]!=x:P[x]=P[P[x]];x=P[x]
    return x
for g in G:
    if g[6]:P[top(f'S{g[5]}')]=top(f'T{g[6]}')
for g in G:g[5]=top(f'S{g[5]}')
# fit
lg=collections.defaultdict(collections.Counter)
for g in G:lg[g[1]][g[5]]+=1;lg[g[2]][g[5]]+=1
T={t:i for i,t in enumerate(lg)};home={t:c.most_common(1)[0][0] for t,c in lg.items()};L={l:i for i,l in enumerate(sorted(set(home.values())))};C={l:i for i,l in enumerate(sorted({g[5] for g in G}))}
nT,nL,nC=len(T),len(L),len(C);tl=np.array([L[home[t]] for t in T]);h=np.array([T[g[1]] for g in G]);a=np.array([T[g[2]] for g in G]);c=np.array([C[g[5]] for g in G])
x=np.minimum([g[3] for g in G],6).astype(float);y=np.minimum([g[4] for g in G],6).astype(float);w=.5**((T0-np.array([g[0] for g in G]))/HALF);I=np.cumsum([2,nT,nT,nL,nC,nC])
un=lambda p:(p[0],p[1],p[2:I[1]],p[I[1]:I[2]],p[I[2]:I[3]],p[I[3]:I[4]],p[I[4]:I[5]])
def loss(p):
    mu,ho,A,D,S,Kc,V=un(p);d=S[tl[h]]-S[tl[a]];v=(ho+V[c])/2
    lx=np.clip(mu+Kc[c]+v+A[h]-D[a]+d,-4,2.2);ly=np.clip(mu+Kc[c]-v+A[a]-D[h]-d,-4,2.2);ex,ey=np.exp(lx),np.exp(ly);rx,ry=w*(ex-x),w*(ey-y)
    F=(w*(ex-x*lx+ey-y*ly)).sum()+RS/4*((A+D)**2).sum()+RG/4*((A-D)**2).sum()+RL/2*(S**2).sum()+RK*(Kc**2).sum()+RV*(V**2).sum();q=RS/2*(A+D);z=RG/2*(A-D)
    b=np.bincount;g=np.zeros_like(p);g[0]=(rx+ry).sum();g[1]=(rx-ry).sum()/2;g[2:I[1]]=b(h,rx,nT)+b(a,ry,nT)+q+z;g[I[1]:I[2]]=-b(a,rx,nT)-b(h,ry,nT)+q-z
    g[I[2]:I[3]]=b(tl[h],rx-ry,nL)-b(tl[a],rx-ry,nL)+RL*S;g[I[3]:I[4]]=b(c,rx+ry,nC)+2*RK*Kc;g[I[4]:I[5]]=b(c,(rx-ry)/2,nC)+2*RV*V;return F,g
p=np.zeros(I[5]);p[:2]=.25;mu,ho,A,D,S,Kc,V=un(minimize(loss,p,jac=True,method='L-BFGS-B',options={'maxiter':250}).x)
n=np.bincount(h,w,nT)+np.bincount(a,w,nT)
# pair our club names with the feed's team ids: the same club keeps meeting the same scores on the same days
R=[r for r in load() if (end-r[0]).days<DAYS];ep=dt.date(1970,1,1);day=collections.defaultdict(list)
for g in G:day[int(g[0]),g[3],g[4]].append(g)
key=lambda r,i:(CTRY.get(r[1],r[1]),r[i]);cand=lambda r:[g for k in(-1,0,1) for g in day.get(((r[0]-ep).days+k,r[4],r[5]),[])]
Q=collections.defaultdict(collections.Counter);N=collections.Counter()
for r in R:
    q=cand(r)
    for i in(2,3):
        N[key(r,i)]+=1
        for t in{g[i-1] for g in q}:Q[key(r,i)][t]+=1
M={}
for t,q in Q.items():
    z=q.most_common(2)
    if z[0][1]>=max(3,.6*N[t]) and(len(z)<2 or z[1][1]<.7*z[0][1]):M[t]=z[0][0]
comp=collections.defaultdict(collections.Counter);now_l={}
for r in R:
    for i in(2,3):now_l[key(r,i)]=r[1]
    for g in cand(r):
        if M.get(key(r,2))==g[1] and M.get(key(r,3))==g[2]:comp[r[1]][g[5]]+=1+((end-r[0]).days<120)*3
f3=lambda v:round(float(v),3);teams={};leagues={}
for l,q in comp.items():
    k=C[q.most_common(1)[0][0]];v=(ho+V[k])/2;leagues[l]=[f3(mu+Kc[k]+v),f3(mu+Kc[k]-v)]
for t,m in M.items():
    i=T[m]
    if n[i]>=3:s=S[tl[i]];teams[f'{now_l[t]}/{t[1]}']=[f3(A[i]+s),f3(D[i]+s)]
if len(teams)<500 or len(leagues)<30:sys.exit(f'YENI PROBLEM teams {len(teams)} leagues {len(leagues)}')
json.dump(dict(at=now.isoformat(timespec='seconds').replace('+00:00','Z'),n=len(G),l=leagues,t=teams),open(OUT,'w'),ensure_ascii=False,separators=(',',':'))
print('YENI OK',len(G),'results',nC,'competitions',len(teams),'teams of',len(Q),len(leagues),'leagues')
# WORLD.json: goal rates for every match of the next 40 hours on Misli's list, also in leagues the page has no table for.
# The betting list uses other team ids; each team's recent matches (shared match ids) tell which team it is.
def world(out):
    def get(u):
        r=subprocess.run(['curl','-sf','--compressed','-m','30','-H','X-Domain-Type: MISLI','-H','channel-type: WEB','https://apivx.misli.az/api/web/v1/'+u],capture_output=True)
        try:return json.loads(r.stdout)['data']
        except Exception:return None
    ids={}
    for k in range(DAYS+1):
        f=f'{CACHE}/{end-dt.timedelta(days=k)}.json'
        if os.path.exists(f):
            for g in json.load(open(f)):ids[g[0]]=g[2:4]
    ev=[e for e in (get('sportsbook/events/SOCCER/1/0') or {}).get('e',[]) if T0-.15<e['d']/864e5<T0+1.7]
    with cf.ThreadPoolExecutor(6) as p:perf=list(p.map(lambda e:get(f"statistics/match/{e['i']}/performance"),ev))
    same=collections.defaultdict(collections.Counter)
    for q in perf:
        for m in (z for v in (q or {}).values() if isinstance(v,list) for z in v):
            if m.get('i') in ids:
                for k,t in zip(('ht','at'),ids[m['i']]):same[m[k]['i']][t]+=1
    o={}
    for e,q in zip(ev,perf):
        r=[]
        for k in('homeTeam','awayTeam'):
            z=collections.Counter(m[j]['i'] for m in (q or {}).get(k) or [] for j in('ht','at')).most_common(1)
            t=same[z[0][0]].most_common(1)[0][0] if z and same[z[0][0]] else None
            if t in T and n[T[t]]>=5:r.append(T[t])
        if len(r)<2:continue
        i,j=r;c=C[home[list(T)[i]]];v=(ho+V[c])/2;d=S[tl[i]]-S[tl[j]]
        o[e['i']]=dict(d=dt.datetime.fromtimestamp(e['d']/1000,dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),n=[e['ph'],e['pa']],r=[f3(np.exp(mu+Kc[c]+v+A[i]-D[j]+d)),f3(np.exp(mu+Kc[c]-v+A[j]-D[i]-d))])
    json.dump(dict(at=now.isoformat(timespec='seconds').replace('+00:00','Z'),m=o),open(out,'w'),ensure_ascii=False,separators=(',',':'));print('WORLD OK',len(o),'of',len(ev))
if len(sys.argv)>3:
    try:world(sys.argv[3])
    except Exception as e:print('WORLD FAILED',repr(e)[:200])
