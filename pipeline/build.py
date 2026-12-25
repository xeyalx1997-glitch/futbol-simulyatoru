import sys,json,glob,os,re,unicodedata;sys.path.insert(0,sys.path[0]);from model import *
SET=json.load(open('settings.json'));fit=SET['fit'];LN={}
base=list(csv.DictReader(open(D+'matches.csv')))
lastd={}
for x in base:lastd[x['Division']]=max(lastd.get(x['Division'],''),x['MatchDate'])
elo={}
R=load();out,T,L=run(R)
pv=dict(P);pv['kh']=0;ov,TV,LV=run(R,pv,True)
# goals rise and fall in all leagues together (autumn 2026: 2.99 a game, a year before 2.70): real against said goals of the last
# weeks, half-life 60 days. One number for all leagues; done league by league it only adds noise (analysis/arasdirma.md)
def level(o):
    a=b=1000.
    for r,q in zip(R,o):
        w=.5**((dt.date.today()-r[0]).days/60)
        if w>.001:a+=w*(r[4]+r[5]);b+=w*(q[0]+q[1])
    return math.log(a/b)
GA,GV=level(out),level(ov);print('goal level now x%.3f x%.3f'%(math.exp(GA),math.exp(GV)))
EV=SET['ev']
HH={}
for r,q in zip(R,out):HH.setdefault((CTRY.get(r[1],r[1]),r[2],r[3]),[]).append((r[0].isoformat(),r[4],r[5],(r[4]-r[5])-(q[0]-q[1])))
last=collections.defaultdict(str)
for r in R:last[r[1]]=max(last[r[1]],r[0].isoformat())
cur=collections.defaultdict(set)
for r in R:
    if r[0].isoformat()>('2026-07-20' if r[1] not in NEW.values() else '2026-02-01'):cur[r[1]]|={r[2],r[3]}
for x in base:
    for s in('Home','Away'):
        if x[s+'Elo'] and x['MatchDate']>'2025-07':elo[(CTRY.get(x['Division'],x['Division']),x[s+'Team'].strip())]=[float(x[s+'Elo']),x['MatchDate']]
ne=0
for d,lg,h,a,gh,ga,*_ in R:   # carry club Elo forward from the last published value
    c=CTRY.get(lg,lg);A,B=elo.get((c,h)),elo.get((c,a))
    if A and B and d.isoformat()>max(A[1],B[1]):
        e=1/(1+10**(-(A[0]+60-B[0])/400));w=20*(1+.5*max(0,abs(gh-ga)-1))*((gh>ga)+.5*(gh==ga)-e);A[0]+=w;B[0]-=w;ne+=1
print('elo games carried',ne)
MAN={}
MAN.update({'Athletic Club':'Ath Bilbao','Club Atlético de Madrid':'Ath Madrid','Manchester City FC':'Man City','Borussia Mönchengladbach':"M'gladbach",'Eintracht Frankfurt':'Ein Frankfurt','Sporting Clube de Portugal':'Sp Lisbon','FC Bayern München':'Bayern Munich','Hamburger SV':'Hamburg','Olympique Lyonnais':'Lyon','Stade Brestois 29':'Brest','FC Internazionale Milano':'Inter','PSV':'PSV Eindhoven','PSV (NED)':'PSV Eindhoven',
'Atleti':'Ath Madrid','Atlético de Madrid':'Ath Madrid','AS Saint-Étienne':'St Etienne','Bayern München':'Bayern Munich','Fortuna Sittard':'For Sittard','Göztepe':'Goztep','Havre Athletic Club':'Le Havre','Heart of Midlothian':'Hearts','Internazionale':'Inter','Istanbul Basaksehir':'Buyuksehyr','Leipzig':'RB Leipzig','Man Utd':'Man United','N.E.C.':'Nijmegen','Olympiacos':'Olympiakos','Paris':'Paris SG','Paris Saint-Germain':'Paris SG','Queens Park Rangers':'QPR','R. Racing Club':'Santander','RC Deportivo':'La Coruna','SC Braga':'Sp Braga','Sporting CP':'Sp Lisbon','Spurs':'Tottenham','Stade Lavallois MFC':'Laval','Stade Rennais FC':'Rennes','Union SG':'St. Gilloise','Vitória SC':'Guimaraes','West Bromwich Albion':'West Brom','Wolverhampton Wanderers':'Wolves','Nottingham Forest':"Nott'm Forest",'Manchester United':'Man United','Manchester City':'Man City','RCD Espanyol':'Espanol','Rayo Vallecano':'Vallecano','Paris FC':'Paris FC','Real Sociedad':'Sociedad'})
MAN.update({'Paris Saint-Germain FC':'Paris SG','Sporting Clube de Braga':'Sp Braga','Vitória Guimarães':'Guimaraes','Manchester United FC':'Man United'})
MAN.update({'RCD Espanyol de Barcelona':'Espanol'})

nz=lambda s:re.sub('[^a-z0-9 ]',' ',unicodedata.normalize('NFD',s.replace('ı','i').replace('ø','o')).encode('ascii','ignore').decode().lower()).split()
bad=set()
def al(n,dv):
    q=MAN.get(n,n)
    if q in cur[dv]:return q
    c=[t for t in cur[dv] if set(nz(t))<=set(nz(q)) or set(nz(q))<=set(nz(t))]
    if not c:bad.add((n,dv));return
    return max(c,key=len)
FS={'epl':'E0','championship':'E1','la-liga':'SP1','serie-a':'I1','bundesliga':'D1','ligue-1':'F1','ligue-2':'F2','eredivisie':'N1','primeira-liga':'P1','super-lig':'T1','scottish-premiership':'SC0','champions-league':'EUR','europa-league':'EUR'}
fix={};TD=dt.datetime.now(dt.timezone.utc).date().isoformat();TB=(dt.datetime.now(dt.timezone.utc)+dt.timedelta(days=21)).date().isoformat();played={(r[1],r[2],r[3]) for r in R if r[0].isoformat()>'2026-07-20'}
def eu(n):
    q=MAN.get(n,n);c=[(l,t) for l in cur if l in CTRY and TIER.get(l,0)==0 or l in('N1','B1','P1','T1','G1') for t in cur[l] if (CTRY.get(l,l),t) in elo and (t==q)]
    if not c:c=[(l,t) for l in cur if TIER.get(l,0)==0 for t in cur[l] if (CTRY.get(l,l),t) in elo and set(nz(t))<=set(nz(q))]
    if not c:bad.add((n,'EUR'));return
    return '/'.join(max(c,key=lambda z:len(z[1])))
for l,dv in FS.items():
    J=json.load(open(f'{D}fdl/{l}.json'));rn=collections.defaultdict(list)
    for m in J:rn[m['RoundNumber']].append(m['DateUtc'])
    for m in J:
        if m['DateUtc']<TD:continue
        h,a=((eu(m['HomeTeam']),eu(m['AwayTeam'])) if dv=='EUR' else (al(m['HomeTeam'],dv),al(m['AwayTeam'],dv)))
        if not h or not a or (dv,h,a) in played:continue
        q=rn[m['RoundNumber']];tbc=int(m['DateUtc']>TB and len(q)>5 and q.count(m['DateUtc'])>=.7*len(q))
        fix[(dv,h,a)]=[m['DateUtc'].replace(' ','T'),tbc,m['Location'],None]
nf={'Argentina':'ARG','Austria':'AUT','Brazil':'BRA','China':'CHN','Denmark':'DEN','Finland':'FIN','Ireland':'IRL','Japan':'JAP','Mexico':'MEX','Norway':'NOR','Poland':'POL','Romania':'ROM','Russia':'RUS','Sweden':'SWE','Switzerland':'SUI','USA':'USA'}
for fn in('fixtures.csv','fixnew.csv'):
    for x in csv.DictReader(open(D+fn,encoding='utf-8-sig')):
        if not x.get('Date') or iso(x['Date'])<TD:continue
        k=(x.get('Div') or nf[x['Country']],(x.get('HomeTeam') or x['Home']).strip(),(x.get('AwayTeam') or x['Away']).strip())
        od=[f(x.get(q)) for q in('AvgH','AvgD','AvgA')];gu=[f(x.get(q)) for q in('Avg>2.5','Avg<2.5')];fix[k]=[iso(x['Date'])+'T'+x['Time']+':00Z',0,'',od if all(od) else None]+([[2.5]+gu] if all(od+gu) else [])
print('UNMAPPED',len(bad))
MP=set()
for l,dv in FS.items():
    for m in json.load(open(f'{D}fdl/{l}.json')):
        for n in(m['HomeTeam'],m['AwayTeam']):
            z=eu(n) if dv=='EUR' else al(n,dv)
            if z and z.split('/')[-1]!=n:MP.add((dv,n,z))
print(' ; '.join(f'{d}:{n}={z}' for d,n,z in sorted(MP)))
for l,dv in FS.items():
    if dv!='EUR':
        s_={al(m['HomeTeam'],dv) for m in json.load(open(f'{D}fdl/{l}.json'))}
        if s_!=cur[dv]:print('MISMATCH',dv,s_^cur[dv])
fix=[[k[0],v[0],k[1],k[2]]+v[1:] for k,v in fix.items()];src='football-data';seen=cur
ST=collections.defaultdict(list)
for lg in cur:
    if lg in NEW.values():continue
    for x in csv.DictReader(open(D+f'fd/{lg}.csv',encoding='utf-8-sig',errors='ignore')):
        if not x['Date']:continue
        for s,t in(('H','A'),('A','H')):ST[(lg,x['HomeTeam' if s=='H' else 'AwayTeam'].strip(),s)].append([f(x.get(k)) for k in(s+'xG',t+'xG',s+'S',t+'S',s+'ST',t+'ST',s+'C',t+'C')])
def stat(k):
    v=ST[k][-10:];o=[]
    for z in zip(*v):
        w=[q for q in z if q is not None];o.append(round(sum(w)/len(w),2) if len(w)>=3 else None)
    return o if any(q is not None for q in o) else None
# Elo -> goals, for clubs of different leagues
E=[(float(x['HomeElo']),float(x['AwayElo']),float(x['FTHome']),float(x['FTAway'])) for x in base if x['HomeElo'] and x['AwayElo'] and x['FTHome'] and x['FTAway'] and '2012'<x['MatchDate']<'2023-07']
E=np.array(E);df=(E[:,0]-E[:,1])/400;n=len(E);z=np.zeros(n)
X=np.vstack([np.c_[np.ones(n),z,df],np.c_[z,np.ones(n),-df]]);y=np.r_[E[:,2],E[:,3]];b=np.array([.4,.1,.5])
for _ in range(10):m=np.exp(X@b);b+=np.linalg.solve(X.T@(X*m[:,None]),X.T@(y-m))
print('elo coef',b,'elo clubs',len(elo))
# validate on real Champions League games
C=[];top={}
for (c,t),v in elo.items():
    if v[1]>'2024':top.setdefault(t,(c,v))
EH=collections.defaultdict(list)
for x in base:
    for s in('Home','Away'):
        if x[s+'Elo'] and x['MatchDate']>'2024-06':EH[(CTRY.get(x['Division'],x['Division']),x[s+'Team'].strip())].append((x['MatchDate'],float(x[s+'Elo'])))
CC={'ENG':'E','ESP':'P','GER':'D','ITA':'I','FRA':'F','NED':'N1','POR':'P1','BEL':'B1','SCO':'S','AUT':'AUT','SUI':'SUI','TUR':'T1','GRE':'G1'}
def ueid(n):
    m=re.match(r'(.*) \((\w+)\)',n)
    if not m or m[2] not in CC:return
    k=CC[m[2]];q=m[1]
    if q in MAN:q=MAN[q]
    c=[t for (cc,t) in EH if cc==k and (t==q or set(nz(t))<=set(nz(q)) and nz(t))]
    return (k,max(c,key=len)) if c else None
miss=set()
for m in json.load(open(D+'of/2024-25.uefa.cl.json'))['matches']:
    s=m.get('score') or {};s=s.get('ft')
    if not s:continue
    a,c=ueid(m['team1']),ueid(m['team2'])
    if not a:miss.add(m['team1'])
    if not c:miss.add(m['team2'])
    if a and c:
        e=[[v for d,v in EH[k] if d<=m['date']] or [EH[k][0][1]] for k in(a,c)];q=(e[0][-1]-e[1][-1])/400
        C.append((np.exp(b[0]+b[2]*q),np.exp(b[1]-b[2]*q),0 if s[0]>s[1] else 1 if s[0]==s[1] else 2))
print('UCL unmatched',miss);euro=None
if C:
    C=np.array(C);p,_=probs(C[:,0],C[:,1],-.06);yy=C[:,2].astype(int);euro=dict(n=len(C),acc=float((p.argmax(1)==yy).mean()),mean=float(p.max(1).mean()));print('UCL',euro,ll(p,yy))
# national teams
I=[(dt.date.fromisoformat(x['date']),x['home_team'],x['away_team'],int(x['home_score']),int(x['away_score']),x['neutral']=='TRUE',x['tournament']) for x in csv.DictReader(open(D+'intl.csv')) if x['date']>'1990' and x['home_score'].isdigit() and x['away_score'].isdigit()]
I.sort(key=lambda r:r[0])
def runi(k,mu,ha,fw,s):
    Q={};o=[]
    for d,h,a,gh,ga,nt,t in I:
        A=Q.setdefault(h,[0,0,0,[],'']);B=Q.setdefault(a,[0,0,0,[],''])
        v=0 if nt else ha;lh=math.exp(min(1.9,mu+v+A[0]-B[1]));la=math.exp(min(1.9,mu-v+B[0]-A[1]));o.append((lh,la,min(A[2],B[2])))
        w=(fw if t=='Friendly' else 1)*k;eh=min(gh,6)-lh;ea=min(ga,6)-la
        kA=w*(1+s*math.exp(-A[2]/15));kB=w*(1+s*math.exp(-B[2]/15))
        A[0]+=kA*eh;B[1]-=kB*eh;B[0]+=kB*ea;A[1]-=kA*ea
        for q,op,x,y,l in((A,a,gh,ga,'N' if nt else 'E'),(B,h,ga,gh,'N' if nt else 'S')):q[2]+=1;q[3]=(q[3]+[(d.isoformat(),x,y,op,l)])[-6:];q[4]=d.isoformat()
    return np.array(o),Q
iy=np.array([0 if r[3]>r[4] else 1 if r[3]==r[4] else 2 for r in I]);idd=np.array([r[0].year for r in I]);best=(9,)
for k in(.025,.04,.06):
  for ha in(.12,.18):
    for fw in(.5,.8):
      o,_=runi(k,.2,ha,fw,2);m=(idd>=2012)&(idd<2022)&(o[:,2]>20);v=ll(probs(o[m,0],o[m,1],-.05)[0],iy[m]);best=min(best,(v,k,.2,ha,fw))
print('intl',best);IP=best[1:];o,Q=runi(*IP,2);m=(idd>=2023)&(o[:,2]>20);p,_=probs(o[m,0],o[m,1],-.05);mx=p.max(1);hit=p.argmax(1)==iy[m];irel=[]
for a,c in((.33,.45),(.45,.55),(.55,.65),(.65,.75),(.75,.85),(.85,1)):
    q=(mx>=a)&(mx<c);irel.append([a,c,int(q.sum()),round(float(mx[q].mean()),3),round(float(hit[q].mean()),3)])
print(irel,'acc',hit.mean(),'ll',ll(p,iy[m]))
r3=lambda v:round(v,3)
teams=[]
def vn(c,t,z,lg):
    q=TV.get((c,t,z)) or TV.get((c,(t,z)))
    if not q:return None
    m=q.get('m',[]);return dict(a=r3(q['a']),d=r3(q['d']),f=r3(sum(q['f'][-5:])/5),m=[x[:4] for x in m[-6:]],r=[len(m),sum(x[1]>x[2] for x in m),sum(x[1]==x[2] for x in m),sum(x[1] for x in m),sum(x[2] for x in m)],s=stat((lg,t,z)))
for lg in seen:
    for t in sorted(seen[lg]):
        c=CTRY.get(lg,lg);q=T[(c,t)]
        if q['lg']!=lg:continue
        e=elo.get((c,t));teams.append(dict(l=lg,t=t,a=r3(q['a']),d=r3(q['d']),h=r3(q['h']),f=r3(sum(q['f'][-5:])/5),n=q['n'],e=round(e[0]) if e else None,v=[vn(c,t,z,lg) for z in 'HA'],m=[]))
nat=[dict(l='INT',t=t,a=r3(q[0]),d=r3(q[1]),h=0,f=0,n=q[2],e=None,m=[[x[0],x[1],x[2],x[3],x[4]] for x in q[3]]) for t,q in sorted(Q.items()) if q[2]>=20 and q[4]>'2024']
os.makedirs('site',exist_ok=True)
def dump(fn,rows):open('site/'+fn,'w').write('[\n'+',\n'.join(json.dumps(x,ensure_ascii=False,separators=(',',':')) for x in rows)+'\n]\n')
dump('teams.json',teams+nat);dump('fixtures.json',sorted(fix,key=lambda x:x[1]))
HR=[]
for lg in cur:
    for h in cur[lg]:
        for a in cur[lg]:
            l=HH.get((CTRY.get(lg,lg),h,a))
            if l:HR.append([lg,h,a,r3(sum(x[3] for x in l[-5:])/(len(l[-5:])+3)),[list(x[:3]) for x in l[-3:]]])
dump('h2h.json',HR);print('h2h',len(HR),os.path.getsize('site/h2h.json'))
meta=dict(leagues={l:dict(mu=[r3(L[l][0]+GA),r3(L[l][1]+GA)],last=last[l]) for l in seen},b=[round(v,4) for v in fit['b']],rho=fit['rho'],elo=[round(float(v),4) for v in b],intl=dict(mu=IP[1],ha=IP[2],rho=-.05,last=max(r[0] for r in I).isoformat(),n=int(m.sum()),acc=float(hit.mean()),rel=irel),euro=euro,total=len(R),ev=EV,vl={l:[r3(LV[l][0]+GV),r3(LV[l][1]+GV)] for l in seen},src=src)
json.dump(meta,open('site/meta.json','w'),indent=0);print(len(teams),len(nat),len(fix),{l:last[l] for l in seen});print(os.path.getsize('site/teams.json'))

# safety: refuse to hand over a broken build
T0=json.load(open('site/teams.json'));F0=json.load(open('site/fixtures.json'))
newest=max(last.values());age=(dt.date.today()-dt.date.fromisoformat(newest)).days
ok=len(T0)>800 and len(HR)>9000 and len([x for x in bad if x[1]!='EUR'])==0 and age<=20 and (len(F0)>50 or dt.date.today().month in(5,6,7))
print('RESULT','OK' if ok else 'PROBLEM','teams',len(T0),'fixtures',len(F0),'h2h',len(HR),'newest',newest,'unmapped',[x for x in bad if x[1]!='EUR'])
sys.exit(0 if ok else 2)
