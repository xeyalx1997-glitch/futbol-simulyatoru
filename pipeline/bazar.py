# How strong a team is, read from bookmakers' closing prices of its past matches (38 leagues) and, with a small weight, from its goals and
# shots. For matches whose own prices are not out yet. Usage, after run.sh in the same folder:
#   python3 bazar.py bazar-start.json OUT.json [log.json]
# bazar-start.json is the state on 1 July 2026, made from the seasons 2019/20-2025/26 by  python3 bazar.py --start DIR OUT
# (DIR: football-data.co.uk files E0_1920.csv ... and ARG.csv ...). log.json: prices the robot saw just before kick-off, for the few days
# until football-data publishes a round. Tuned on August 2020 - June 2023, tested on later matches: analysis/arasdirma.md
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
def run(R,T,L,q=Q):
    'T: team -> [strength, openness, own home edge, matches, league, last day]; L: league -> [goals level, home edge, goals per shot on target, matches]'
    for d,l,h,a,gh,ga,sh,sa,lh,la in sorted(R,key=lambda r:(r[0],r[1],r[2])):
        d=d.toordinal();G=L.setdefault(l,[math.log(1.33)*2,.26,.31,0]);G[3]+=1;X=[]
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
    return T,L
if __name__=='__main__':
    if sys.argv[1]=='--start':
        F=glob.glob(sys.argv[2]+'/*.csv');T,L=run(rows([f for f in F if f[-8:-4]!='2627'],dt.date(1990,1,1),SINCE),{},{});r=lambda v:round(v,5)
        json.dump(dict(l={k:[*map(r,v[:3]),v[3]] for k,v in sorted(L.items())},t={k:[*map(r,v[:4]),*v[4:]] for k,v in sorted(T.items())}),open(sys.argv[3],'w'),ensure_ascii=False,separators=(',',':'));print('START',len(T),'teams',len(L),'leagues');sys.exit()
    S=json.load(open(sys.argv[1]));R=rows(sorted(glob.glob('data/fd/*.csv')),SINCE);n=len(R);seen={}
    for r in R:seen.setdefault((r[1],r[2],r[3]),[]).append(r[0])
    if len(sys.argv)>3 and os.path.exists(sys.argv[3]):
        for x in json.load(open(sys.argv[3]))['m']:
            d=dt.date.fromisoformat(x['d'][:10])
            if x.get('s') and x.get('b') and x.get('r') and not x.get('fr') and x['l'] in S['l'] and all(abs((d-e).days)>9 for e in seen.get((x['l'],x['h'],x['a']),[])):R.append([d,x['l'],x['h'],x['a'],*map(float,x['s']),None,None,*map(math.log,x['r'])])
    T,L=run(R,S['t'],S['l']);now=dt.date.today();c=lambda v,s:round(v*(Q['reg'] if now.toordinal()-s[5]>45 else 1),3)
    cur={(r[1],t) for r in R for t in r[2:4]};out={f'{l}/{t}':[c(s[0],s),c(s[1],s),round(s[2],3)] for l,t in sorted(cur) for s in[T[CTRY.get(l,l)+'/'+t]] if s[4]==l}
    # what the ratings say about the matches of the last eight weeks must be near what happened, otherwise the file is not handed over
    said=real=k=0
    for r in R:
        if (now-r[0]).days<57 and f'{r[1]}/{r[2]}' in out and f'{r[1]}/{r[3]}' in out:a,b=out[f'{r[1]}/{r[2]}'],out[f'{r[1]}/{r[3]}'];m,h=L[r[1]][:2];s=h+a[2]+a[0]-b[0];t=m+a[1]+b[1];said+=math.exp((t+s)/2)+math.exp((t-s)/2);real+=r[4]+r[5];k+=1
    priced=sum(r[8] is not None for r in R);ok=len(out)>650 and len(L)==38 and priced>.9*len(R) and k>300 and abs(said/real-1)<.12
    print('BAZAR','OK' if ok else 'PROBLEM',len(R),'matches,',len(R)-n,'from the log,',priced,'with prices,',len(out),'teams, goals of the last weeks said/real',round(said/max(real,1),3))
    if not ok:sys.exit(4)
    json.dump(dict(at=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z'),last=max(r[0] for r in R).isoformat(),n=len(R),l={k:[round(v[0],3),round(v[1],3)] for k,v in sorted(L.items())},t=out),open(sys.argv[2],'w'),ensure_ascii=False,separators=(',',':'))
