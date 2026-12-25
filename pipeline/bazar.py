# How strong a team is, read from bookmakers' closing prices of its past matches (38 leagues, cups, national teams) and, with a small weight,
# from its goals and shots. For matches whose own prices are not out yet. Usage, after run.sh in the same folder:
#   python3 bazar.py bazar-start.json OUT.json [log.json [kubok.json espn.json]]
# bazar-start.json is the state on 1 July 2026, made from the seasons 2019/20-2025/26 by  python3 bazar.py --start DIR OUT TARIX INTL ESPN
# (DIR: football-data.co.uk files E0_1920.csv ... and ARG.csv ...; TARIX: python3 kubok.py --tarix 2019 2026; INTL: results of national
# teams, data/intl.csv; ESPN: espn.json). log.json: prices the robot saw just before kick-off, for the few days until football-data publishes
# a round. kubok.json: cups and national teams (kubok.py). Tuned on seasons before July 2023, tested on later matches: analysis/arasdirma.md
import csv,math,json,sys,os,glob,datetime as dt
import numpy as np
from model import NEW,SAME,CTRY,TIER
SINCE=dt.date(2026,7,1);Q=dict(ks=.225,kt=.2,k0=.4,tau=5.4,km=.005,kh=.02,gd=.013,gt=.006,sd=.012,st=.008,step=.5,keep=.65,kto=.8,reg=.85,kth=.008,new=-.2,nto=-.055)
# ---- score table: independent Poisson goals, corrected for how real scores differ from them (fewer wins by two and more, more draws).
# u and v are the average goals of the finished table, so they agree with real averages. The page has the same table (mat in index.html)
K=np.arange(11);LF=np.array([math.lgamma(i+1) for i in K]);I,J=np.indices((11,11));AD,SU=abs(I-J),I+J
W=np.exp(-.12*(AD>=2)-.045*np.maximum(AD-2,0)-.05*(SU<=1)+.07*(AD==0)-.05*np.maximum(SU-4,0))
def raw(x,y):
    x,y=np.asarray(x,float)[:,None],np.asarray(y,float)[:,None];M=np.exp(K*np.log(x)-x-LF)[:,:,None]*np.exp(K*np.log(y)-y-LF)[:,None,:]*W;return M/M.sum((1,2),keepdims=True)
means=lambda M:((M*I).sum((1,2)),(M*J).sum((1,2)))
wdl=lambda M:np.stack([M[:,I>J].sum(1),M[:,I==J].sum(1),M[:,I<J].sum(1)],1)
over=lambda M:M[:,SU>2].sum(1)
def table(u,v):
    x,y=np.array(u,float),np.array(v,float)
    for _ in range(3):a,b=means(raw(x,y));x*=u/a;y*=v/b
    return raw(x,y)
def fair(O):
    'chances behind decimal prices: the margin is taken out with a power'
    O=np.asarray(O,float);lo,hi=np.full(len(O),.5),np.full(len(O),3.)
    for _ in range(40):k=(lo+hi)/2;s=((1/O)**k[:,None]).sum(1)>1;lo,hi=np.where(s,k,lo),np.where(s,hi,k)
    p=(1/O)**((lo+hi)/2)[:,None];return p/p.sum(1,keepdims=True)
def newton(F,s,z,n):
    'two equations, two unknowns: s = log of the goals together, z = log of their ratio'
    for _ in range(n):
        e,h=F(s,z),1e-3;a=(F(s+h,z)-e)/h;b=(F(s,z+h)-e)/h;D=a[0]*b[1]-b[0]*a[1];D=np.where(abs(D)<1e-6,1e-6,D)
        s=np.clip(s-np.clip((e[0]*b[1]-b[0]*e[1])/D,-.4,.4),-3,4);z=np.clip(z-np.clip((a[0]*e[1]-e[0]*a[1])/D,-.4,.4),-5,5)
        if abs(e).max()<1e-7:break
    return raw(np.exp((s+z)/2),np.exp((s-z)/2))
def goals(P,q=None):
    'average goals behind home/draw/away and over 2.5. Without a price for 2.5 the draw chance tells the number of goals (line fitted on 22 leagues)'
    g=P[:,0]-P[:,2];z=.62*np.log(P[:,0]/P[:,2]);s=np.full(len(P),.55);sup=lambda s,z,f:(lambda p,M:np.stack([p[:,0]-p[:,2]-g,f(p,M)]))(*(lambda M:(wdl(M),M))(raw(np.exp((s+z)/2),np.exp((s-z)/2))))
    if q is None:a,b=means(newton(lambda s,z:sup(s,z,lambda p,M:p[:,1]-P[:,1]),s,z,30));t=a+b;f=(.757*t+.544)/t;q=over(table(f*a,f*b))
    return means(newton(lambda s,z:sup(s,z,lambda p,M:over(M)-q),s,z,20))
# ---- data
def num(x):
    try:v=float(x);return v if v==v else None
    except(TypeError,ValueError):return None
def rows(files,since,until=None):
    'played matches: date, league, home, away, goals, shots on target, log of the average goals behind the closing price'
    R=[]
    for p in files:
        for x in csv.DictReader(open(p,encoding='utf-8-sig',errors='ignore')):
            old='Div' in x;gh,ga=(num(x.get(k)) for k in(('FTHG','FTAG') if old else('HG','AG')))
            if gh is None or ga is None or not x.get('Date'):continue
            a,b,c=x['Date'].split('/');d=dt.date(int(c)+(2000 if len(c)<3 else 0),int(b),int(a))
            if d<since or until and d>=until:continue
            h,w=((x[k] or '').strip() for k in(('HomeTeam','AwayTeam') if old else('Home','Away')));pr=lambda pre,s:(lambda v:v if all(z and z>1 for z in v) else None)([num(x.get(pre+k)) for k in s])
            o=pr('AvgC','HDA') or(pr('Avg','HDA') if old else pr('PSC','HDA'));u=(pr('AvgC',('>2.5','<2.5')) or pr('Avg',('>2.5','<2.5'))) if old else None
            R.append([d,x['Div'] if old else NEW[os.path.basename(p)[:-4]],SAME.get(h,h),SAME.get(w,w),gh,ga,*([num(x.get('HST')),num(x.get('AST'))] if old else [None]*2),None,None,o,u,old])
    for z in(0,1):   # with and without a price for 2.5 goals; the 22 European leagues must have both
        q=[r for r in R if r[10] and(z==1)==bool(r[11]) and(z==1 or not r[12])]
        for i in range(0,len(q),6000):
            k=q[i:i+6000];a,b=goals(fair([r[10] for r in k]),fair([r[11] for r in k])[:,0] if z else None)
            for r,x,y in zip(k,np.log(a),np.log(b)):r[8],r[9]=float(x),float(y)
    return [r[:10] for r in R]
# ---- rating
def league(r,T,L,q=Q):
    'T: team -> [strength, openness, own home edge, matches, league, last day]; L: league -> [goals level, home edge, goals per shot on target, matches]'
    d,l,h,a,gh,ga,sh,sa,lh,la=r;d=d.toordinal();G=L.setdefault(l,[math.log(1.33)*2,.26,.31,0]);G[3]+=1;X=[]
    for t in(h,a):
        k=CTRY.get(l,l)+'/'+t;s=T.get(k)
        if s is None:n=G[3]>150;s=T[k]=[q['new'] if n else 0.,q['nto'] if n else 0.,0.,0.,l,d]
        if s[4]!=l:s[0]=s[0]*q['keep']+q['step']*(TIER.get(l,0)-TIER.get(s[4],0));s[1]*=q['kto'];s[4]=l;s[3]=min(s[3],3.)
        if d-s[5]>45:s[0]*=q['reg'];s[1]*=q['reg'];s[3]=min(s[3],5.)
        s[5]=d;X.append(s)
    x,z=X;ps=G[1]+x[2]+x[0]-z[0];pt=G[0]+x[1]+z[1]
    if lh is not None:
        es=lh-la-ps;et=lh+la-pt
        for s,w in((x,1),(z,-1)):f=q['k0']*math.exp(-s[3]/q['tau']);s[0]+=w*(q['ks']+f)*es;s[1]+=(q['kt']+f/2)*et
        G[1]+=q['kh']*es;G[0]+=q['km']*et;x[2]+=q['kth']*es;b1,b2=math.exp(lh),math.exp(la)
    else:b1,b2=math.exp((pt+ps)/2),math.exp((pt-ps)/2)
    def learn(e,f,kd,ko):
        for s,w in((x,1),(z,-1)):s[0]+=w*kd*(e-f);s[1]+=ko*(e+f)
    learn(gh-b1,ga-b2,q['gd'],q['gt'])
    if sh is not None and sa is not None:learn(sh*G[2]-b1,sa*G[2]-b2,q['sd'],q['st']);G[2]+=.002*((gh+ga)-(sh+sa)*G[2])/9
    x[3]+=1;z[3]+=1
# ---- cups. Here the clubs' strengths learn from league and cup matches together. The two clubs' strengths are compared on one scale: each league has its gap to the others (Z: league -> [gap, goals, matches]), learnt
# from the prices of matches between its clubs and foreign or lower-league ones. g: how much of the difference in strength counts in each kind of
# cup and the home edge added there; h: the share of the home side's league home edge (x: the same for clubs outside our leagues); o, m, mm:
# openness, goals level, fewer goals in uneven matches; n: edge on neutral ground, and of a side that plays its European home matches abroad;
# rv: share of the home edge the away side has in its own country; mf: more goals in friendlies. The page uses the same numbers (cup in index.html)
CUP=dict(g=dict(u=[.99,.09],s=[.98,.02],d=[.83,.02],a=[.87,.17],f=[.54,-.04]),h=.9,x=.28,o=.91,m=.54,mm=-.03,n=[.01,.2],rv=.5,mf=.19)
KC=dict(kl=.0265,kl0=.3,tl=20,ks=.21,kt=.15,kg=.016,xs=.36,xs0=.25,tx=16,xt=.1,new=-1.4,gd=.006,gt=.004)
GAP0={'E0':0.,'SP1':-.22,'D1':-.27,'I1':-.35,'F1':-.51,'E1':-.8,'E2':-1.2,'E3':-1.55,'EC':-1.9,'SC0':-1.4,'SC1':-2.1,'SC2':-2.7,'SC3':-3.1,'D2':-.9,'I2':-.9,'SP2':-.9,'F2':-.9}
def kind(g,x,z):return g if g in 'uaf' else 's' if x[4]==z[4] else 'd'
def between(g,x,z,L,Z,at,d,c=CUP):
    'log of the ratio and of the product of the average goals in a cup match. x, z: the clubs; at: the place, see kubok.py; d: the day'
    k,b=c['g'][g];e=b+c['h']*(L[x[4]][1] if x[4]!='X' else c['x']);e=-c['rv']*e if at<0 else c['n'][at-1] if at else e;f=[Q['reg'] if s[4]!='X' and d-s[5]>45 else 1. for s in(x,z)];o=lambda s:Z.get(s[4],[0.,0.])
    s=e+k*(x[0]*f[0]-z[0]*f[1])+o(x)[0]-o(z)[0];return s,c['m']+c['o']*(x[1]*f[0]+z[1]*f[1])+o(x)[1]+o(z)[1]+c['mm']*abs(s)+(c['mf'] if g=='f' else 0)
def cup(r,T,L,Z,q=KC):
    'returns what was said before the match, None when a club is not known well enough'
    d,g,h,a,gh,ga,lh,la,at=r;d=d.toordinal();X=[]
    for k in(h,a):
        s=T.get(k)
        if s is None and k[:2]=='X/':s=T[k]=[q['new'],0.,0.,0.,'X',d]
        if s is None or s[4]!='X' and(s[3]<5 or d-s[5]>150):return None
        if s[4]!='X':Z.setdefault(s[4],[GAP0.get(s[4],-1.),0.,0])
        X.append(s)
    x,z=X;g=kind(g,x,z);ps,pt=said=between(g,x,z,L,Z,at,d)
    if g=='f':return said
    if lh is not None:
        es,et=lh-la-ps,lh+la-pt;out='X' in(x[4],z[4])
        if x[4]!=z[4] and not out:
            for s,w in((x,1),(z,-1)):c=Z[s[4]];c[0]+=w*(q['kl']+q['kl0']*math.exp(-c[2]/q['tl']))*es;c[1]+=q['kg']*et;c[2]+=1
        for s,w in((x,1),(z,-1)):
            if s[4]=='X':f=q['xs0']*math.exp(-s[3]/q['tx']);s[0]+=w*(q['xs']+f)*es;s[1]+=(q['xt']+f/2)*et;s[3]+=1;s[5]=d
            else:f=.5 if out else 1;s[0]+=w*f*q['ks']*es;s[1]+=f*q['kt']*et
        b1,b2=math.exp(lh),math.exp(la)
    else:b1,b2=math.exp((pt+ps)/2),math.exp((pt-ps)/2)
    if gh is not None:
        for s,w in((x,1),(z,-1)):s[0]+=w*q['gd']*((gh-b1)-(ga-b2));s[1]+=q['gt']*((gh-b1)+(ga-b2))
    return said
# ---- national teams: N: team -> [strength, openness, matches, matches with prices, last day]. Results since 1990, prices since 2021
NT=dict(m=.76,h=.32,k=.8,mm=-.14,mf=.05);KN=dict(kg=.052,ko=.011,fw=.9,s=7.2,tau=40,ks=.15,kt=.1,k0=.1,tp=12,xg=.5,cap=6)
def facing(x,z,at,fr,c=NT):s=c['h']*(0 if at>0 else -1 if at else 1)+c['k']*(x[0]-z[0]);return s,c['m']+x[1]+z[1]+c['mm']*abs(s)+(c['mf'] if fr else 0)
def nation(r,N,q=KN):
    d,g,h,a,gh,ga,lh,la,at=r;x,z=(N.setdefault(t,[0.,0.,0,0,'']) for t in(h,a));ps,pt=said=facing(x,z,at,g=='p');w=q['fw'] if g=='p' else 1.
    if lh is not None:
        es,et=lh-la-ps,lh+la-pt
        for s,v in((x,1),(z,-1)):f=q['k0']*math.exp(-s[3]/q['tp']);s[0]+=v*(q['ks']+f)*es;s[1]+=(q['kt']+f/4)*et;s[3]+=1
        b1,b2=math.exp(lh),math.exp(la);w*=q['xg']
    else:b1,b2=(math.exp(min(1.9,v)) for v in((pt+ps)/2,(pt-ps)/2))
    for s,v in((x,1),(z,-1)):
        if gh is not None:e,f=min(gh,q['cap'])-b1,min(ga,q['cap'])-b2;k=w*(1+q['s']*math.exp(-s[2]/q['tau']));s[0]+=v*k*q['kg']*(e-f);s[1]+=k*q['ko']*(e+f)
        s[2]+=1;s[4]=d.isoformat()
    return said
def run(R,T,L,K=(),Z=None,N=None,tell=None):
    'all matches in the order they were played: R leagues, K cups and national teams (rows of cups()). tell(row, said) gets every cup forecast'
    E=[(r[0],0,r[1],r[2],r) for r in R]+[(r[0],1,r[1],r[2],r) for r in K]
    for d,c,_,_,r in sorted(E,key=lambda e:e[:4]):
        if not c:league(r,T,L);continue
        s=nation(r,N) if r[1] in 'np' else cup(r,T,L,Z)
        if tell and s:tell(r,s)
    return T,L
def cups(M,J):
    'rows of kubok.py -> date, group, both sides as the ratings call them, goals, log goals behind the prices, place. J: espn.json'
    G={v[0]:v[1] for v in J['cup'].values()};o=[]
    for d,c,i,j,h,a,gh,ga,lh,la,at,_ in M:
        g=G.get(c)
        if not g:continue
        name=(lambda i,n:J['nat'].get(i,n)) if g in 'np' else (lambda i,n:(lambda v:CTRY.get(v[0],v[0])+'/'+v[1] if v else 'X/'+i)(J['teams'].get(i)));o.append((dt.date.fromisoformat(d),g,name(i,h),name(j,a),gh,ga,lh,la,at))
    return o
if __name__=='__main__':
    if sys.argv[1]=='--start':
        ES=json.load(open(sys.argv[6]));F=glob.glob(sys.argv[2]+'/*.csv');CM=cups([m for m in json.load(open(sys.argv[4])) if m[0]<SINCE.isoformat()],ES);D={(k[0].toordinal(),*k[2:4]) for k in CM if k[1] in 'np'}
        # national teams before ESPN's list, and what it lacks: all results since 1990 (the same match may be a day apart, or listed the other way round)
        for x in csv.DictReader(open(sys.argv[5])):
            if not('1990'<x['date']<SINCE.isoformat() and x['home_score'].isdigit() and x['away_score'].isdigit()):continue
            d=dt.date.fromisoformat(x['date']);h,a=x['home_team'],x['away_team']
            if not any((d.toordinal()+i,*p) in D for i in(-1,0,1) for p in((h,a),(a,h))):CM.append((d,'p' if x['tournament']=='Friendly' else 'n',h,a,int(x['home_score']),int(x['away_score']),None,None,int(x['neutral']=='TRUE')))
        T,L,KT,KL,Z,N={},{},{},{},{},{};R=rows([f for f in F if f[-8:-4]!='2627'],dt.date(1990,1,1),SINCE);run(R,T,L);run(R,KT,KL,CM,Z,N);r=lambda v:round(v,5);lg=lambda L:{k:[*map(r,v[:3]),v[3]] for k,v in sorted(L.items())};tm=lambda T:{k:[*map(r,v[:4]),*v[4:]] for k,v in sorted(T.items())}
        json.dump(dict(l=lg(L),t=tm(T),kl=lg(KL),kt=tm(KT),z={k:[r(v[0]),r(v[1]),v[2]] for k,v in sorted(Z.items())},n={k:[r(v[0]),r(v[1]),*v[2:]] for k,v in sorted(N.items()) if v[4]>'2020'}),open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'));print('START',len(T),'clubs, with cups',len(KT),len(L),'leagues',len(N),'national teams');sys.exit()
    S=json.load(open(sys.argv[1]));R=rows(sorted(glob.glob('data/fd/*.csv')),SINCE);n=len(R);seen={}
    for r in R:seen.setdefault((r[1],r[2],r[3]),[]).append(r[0])
    if len(sys.argv)>3 and os.path.exists(sys.argv[3]):
        for x in json.load(open(sys.argv[3]))['m']:
            d=dt.date.fromisoformat(x['d'][:10])
            if x.get('s') and x.get('b') and x.get('r') and not x.get('fr') and x['l'] in S['l'] and all(abs((d-e).days)>9 for e in seen.get((x['l'],x['h'],x['a']),[])):R.append([d,x['l'],x['h'],x['a'],*map(float,x['s']),None,None,*map(math.log,x['r'])])
    # cups: without their file the leagues go on alone
    ES,M=({},{'m':[]}) if len(sys.argv)<6 or not os.path.exists(sys.argv[4]) else (json.load(open(f)) for f in(sys.argv[5],sys.argv[4]));CM=cups(M['m'],ES) if ES else [];name={i:n for m in M['m'] for i,n in((m[2],m[4]),(m[3],m[5]))};miss=[];now=dt.date.today()
    def tell(r,s):
        if r[6] is not None and r[1]!='f' and (now-r[0]).days<150:miss.append((r[1] in 'np',abs(s[0]-r[6]+r[7])))
    # cups have their own strengths of the same clubs: learning from cup matches too did not make the league forecasts better (analysis/arasdirma.md)
    T,L=run(R,S['t'],S['l']);KT,KL=run(R,S['kt'],S['kl'],CM,S['z'],S['n'],tell);c=lambda v,s:round(v*(Q['reg'] if now.toordinal()-s[5]>45 else 1),3)
    cur={(r[1],t) for r in R for t in r[2:4]};both=lambda T,n:{f'{l}/{t}':[c(s[0],s),c(s[1],s),round(s[2],3)][:n] for l,t in sorted(cur) for s in[T[CTRY.get(l,l)+'/'+t]] if s[4]==l};out=both(T,3)
    # what the ratings say about the matches of the last eight weeks must be near what happened, otherwise the file is not handed over
    said=real=k=0
    for r in R:
        if (now-r[0]).days<57 and f'{r[1]}/{r[2]}' in out and f'{r[1]}/{r[3]}' in out:a,b=out[f'{r[1]}/{r[2]}'],out[f'{r[1]}/{r[3]}'];m,h=L[r[1]][:2];s=h+a[2]+a[0]-b[0];t=m+a[1]+b[1];said+=math.exp((t+s)/2)+math.exp((t-s)/2);real+=r[4]+r[5];k+=1
    priced=sum(r[8] is not None for r in R);ok=len(out)>650 and len(L)==38 and priced>.9*len(R) and k>300 and abs(said/real-1)<.12
    print('BAZAR','OK' if ok else 'PROBLEM',len(R),'matches,',len(R)-n,'from the log,',priced,'with prices,',len(out),'teams, goals of the last weeks said/real',round(said/max(real,1),3))
    if not ok:sys.exit(4)
    # cup and national forecasts of the last months against the prices of those matches (log of the goals ratio): tested at .15 and .27
    e=[[m for z,m in miss if z==w] for w in(0,1)];good=[len(v)>30 and sum(v)/len(v)<.33 for v in e];print('CUPS',len(CM),'matches, away from the prices',*(f'{len(v)}: {sum(v)/max(1,len(v)):.3f}' for v in e),'' if all(good) else 'PROBLEM')
    r3=lambda v:round(v,3);FA=set(ES.get('nat',{}).values());X={k[2:]:[name[k[2:]],r3(s[0]),r3(s[1]),M.get('land',{}).get(k[2:])] for k,s in sorted(KT.items()) if k[:2]=='X/' and s[3]>=3 and k[2:] in name}
    json.dump(dict(at=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'),last=max(r[0] for r in R).isoformat(),n=len(R),l={k:[r3(v[0]),r3(v[1])] for k,v in sorted(L.items())},t=out,**(dict(cup=CUP,g={k:[r3(v[1]),*map(r3,S['z'].get(k,[GAP0.get(k,-1.),0.])[:2])] for k,v in sorted(KL.items())},k=both(KT,2),x=X) if good[0] else {}),**(dict(nat=NT,nt={k:[r3(v[0]),r3(v[1])] for k,v in sorted(S['n'].items()) if v[2]>=20 and v[4]>str(now.year-2) and k in FA}) if good[1] else {})),open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
