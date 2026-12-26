# Looks for connections bookmakers miss: rules found on seasons before 2023/24, checked on later ones.
#   python3 elaqe_axtar.py DIR SEED     DIR: football-data.co.uk files E0_1920.csv ...; SEED 0: real results, 1, 2, ...: random results drawn
# from the bookmakers' chances, which shows how many 'connections' luck alone gives (analysis/arasdirma.md)
import csv,glob,numpy as np,collections,datetime as D,sys
def fair(O):
    q=1/np.array(O);lo=np.full(len(q),.3);hi=np.full(len(q),3.)
    for _ in range(35):m=(lo+hi)/2;s=(q**m[:,None]).sum(1);lo=np.where(s>1,m,lo);hi=np.where(s>1,hi,m)
    p=q**m[:,None];return p/p.sum(1,keepdims=True)
DIR=sys.argv[1];seed=int(sys.argv[2]);R=[]
fl=lambda r,k,d=np.nan:float(r[k]) if r.get(k) not in(None,'') else d
for f in glob.glob(DIR+'/*_*.csv'):
    for r in csv.DictReader(open(f,encoding='utf-8-sig',errors='ignore')):
        try:
            d=r['Date'];d=D.datetime.strptime(d,'%d/%m/%Y' if len(d)==10 else '%d/%m/%y');c=[float(r['AvgC'+k]) for k in('H','D','A','>2.5','<2.5')];e=[float(r['Avg'+k]) for k in('H','D','A','>2.5','<2.5')]
            if min(c+e)<=1:continue
            R.append(dict(d=d,l=r['Div'],h=r['HomeTeam'],a=r['AwayTeam'],x=int(r['FTHG']),y=int(r['FTAG']),c=c,e=e,mx=[fl(r,'MaxC'+k) for k in'HDA'],hs=fl(r,'HST',4),as_=fl(r,'AST',4),t=int((r.get('Time') or '15:00').split(':')[0]),ref=r.get('Referee') or '',ah=fl(r,'AHCh',0)))
        except(KeyError,ValueError,TypeError):pass
R.sort(key=lambda r:r['d']);n=len(R);O=np.array([r['c'] for r in R]);P=fair(O[:,:3]);U=fair(O[:,3:]);E=fair([r['e'][:3] for r in R]);EU=fair([r['e'][3:] for r in R]);MX=np.array([r['mx'] for r in R])
C=collections.defaultdict(list);H=collections.defaultdict(list);T=collections.defaultdict(lambda:[0,0,0]);RF=collections.defaultdict(list);teams=collections.defaultdict(set);HH=collections.defaultdict(list)
seas=np.array([r['d'].year-(r['d'].month<7) for r in R])
for r,z in zip(R,seas):teams[r['l'],z].update((r['h'],r['a']))
def put(k,i,v):
    if v:C[k].append(i)
for i,r in enumerate(R):
    l,z,d=r['l'],seas[i],r['d'];tb=sorted(teams[l,z],key=lambda t:(-T[l,z,t][0],-T[l,z,t][1]));N=len(tb);pos={}
    for s,t in(('home',r['h']),('away',r['a'])):
        q=H[l,t];g=T[l,z,t][2];rk=tb.index(t)+1
        if g>=6:
            pos[s]=rk;put(s+' top 4',i,rk<=4);put(s+' bottom 4',i,rk>N-4);put(s+' mid table',i,N*.35<rk<=N*.7);left=2*(N-1)-g;put('last 5 rounds',i,left<=5 and s=='home');put(s+' mid table, last 8 rounds',i,left<=8 and N*.35<rk<=N*.65);put(s+' bottom 5, last 8 rounds',i,left<=8 and rk>N-5)
        put('first 5 rounds',i,g<5 and s=='home');put(s+' new in league',i,z>2019 and t not in teams.get((l,z-1),()))
        if len(q)>=6:
            w=q[-6:];put(s+' 3+ draws in 6',i,sum(a[0]==0 for a in w)>=3);put(s+' no draw in 6',i,all(a[0]!=0 for a in w));put(s+' overperforms price',i,sum(a[2] for a in w)>1.8);put(s+' underperforms price',i,sum(a[2] for a in w)<-1.8);put(s+' lucky (shots)',i,sum(a[3] for a in w)<=-6 and sum(a[0] for a in w)>0);put(s+' unlucky (shots)',i,sum(a[3] for a in w)>=6 and sum(a[0] for a in w)<=0);put(s+' 5+ of 6 over',i,sum(a[1]>2 for a in w)>=5);put(s+' 5+ of 6 under',i,sum(a[1]<3 for a in w)>=5);put(s+' rest <=4',i,(d-w[-1][4]).days<=4);put(s+' rest 12+',i,12<=(d-w[-1][4]).days<60);put(s+' lost last',i,w[-1][0]<0);put(s+' won last',i,w[-1][0]>0);put(s+' lost by 3+ last',i,w[-1][0]<=-3);put(s+' two home/away in a row',i,w[-1][5]==s)
    if len(pos)==2:put('neighbours in table',i,abs(pos['home']-pos['away'])<=2);put('gap 10+ places',i,abs(pos['home']-pos['away'])>=10)
    q=RF[r['ref']]
    if r['ref'] and len(q)>=30:m=np.mean(q[-80:],0);put('referee many goals',i,m[0]>.15);put('referee few goals',i,m[0]<-.15);put('referee home side',i,m[1]>.05);put('referee away side',i,m[1]<-.05)
    q=HH[l,frozenset((r['h'],r['a']))];put('last 2 meetings drawn 1+',i,len(q)>1 and 0 in[a[0] for a in q[-2:]]);put('last 3 meetings under',i,len(q)>2 and all(a[1]<3 for a in q[-3:]));put('last 3 meetings over',i,len(q)>2 and all(a[1]>2 for a in q[-3:]))
    x,y=r['x'],r['y'];q.append((x-y,x+y));w=0 if x>y else 1 if x==y else 2
    if r['ref']:RF[r['ref']].append((x+y-2.7,(w==0)-P[i,0]))
    for t,g,p,sh,s in((r['h'],x-y,P[i,0]+P[i,1]/3,r['hs']-r['as_'],'home'),(r['a'],y-x,P[i,2]+P[i,1]/3,r['as_']-r['hs'],'away')):
        k=T[l,z,t];pt=3*(g>0)+(g==0);k[0]+=pt;k[1]+=g;k[2]+=1;H[l,t].append((g,x+y,pt/3-p,sh-g,d,s))
    put('early',i,r['t']<14);put('evening',i,r['t']>=19);put('midweek',i,0<d.weekday()<4);put('friday',i,d.weekday()==4);put('monday',i,d.weekday()==0);put('sunday',i,d.weekday()==6)
    for a,b in((8,9),(10,11),(12,12),(1,2),(3,3),(4,5)):put(f'months {a}-{b}',i,a<=d.month<=b)
A=lambda k,m:C.__setitem__(k,list(np.where(m)[0]))
for k,L in(('home',0),('away',2)):
    for a,b in((0,.18),(.18,.25),(.25,.33),(.33,.4),(.4,.5),(.5,.6),(.6,.72),(.72,1)):A(f'{k} {a}-{b}',(P[:,L]>=a)&(P[:,L]<b))
    m=P[:,L]-E[:,L];A(k+' price in 2+',m>=.02);A(k+' price out 2+',m<=-.02);A(k+' books disagree',MX[:,L]/O[:,L]>1.12)
for a,b in((0,.42),(.42,.48),(.48,.54),(.54,.6),(.6,1)):A(f'over {a}-{b}',(U[:,0]>=a)&(U[:,0]<b))
A('goals price up',U[:,0]-EU[:,0]>=.02);A('goals price down',U[:,0]-EU[:,0]<=-.02);A('any',np.ones(n,bool))
names=[k for k in C if len(C[k])>250];B=np.zeros((len(names),n),np.float32)
for j,k in enumerate(names):B[j,C[k]]=1
x=np.array([r['x'] for r in R]);y=np.array([r['y'] for r in R]);W=np.where(x>y,0,np.where(x==y,1,2));ov=x+y>2
if seed:
    g=np.random.default_rng(seed);u=g.random(n);W=np.where(u<P[:,0],0,np.where(u<P[:,0]+P[:,1],1,2));ov=g.random(n)<U[:,0]
bets={'home':(P[:,0],W==0,O[:,0]),'draw':(P[:,1],W==1,O[:,1]),'away':(P[:,2],W==2,O[:,2]),'over':(U[:,0],ov,O[:,3]),'under':(U[:,1],~ov,O[:,4])}
tr=seas<2023;lg=np.array([r['l'] for r in R]);out=[];tot=0
for g in['ALL']+sorted(set(lg)):
    m=(lg==g)|(g=='ALL');a=m&tr;b=m&~tr;Ba,Bb=B[:,a],B[:,b];ca,cb=Ba@Ba.T,Bb@Bb.T;need=(500,250) if g=='ALL' else(150,80);ok=np.triu((ca>=need[0])&(cb>=need[1]))
    tot+=ok.sum()*5
    for k,(p,w,o) in bets.items():
        f=((w-p)).astype(np.float32);v=(p*(1-p)).astype(np.float32);ret=(w*o).astype(np.float32)
        G=lambda M,q:(M*q)@M.T
        with np.errstate(all='ignore'):za=G(Ba,f[a])/np.sqrt(G(Ba,v[a]));zb=G(Bb,f[b])/np.sqrt(G(Bb,v[b]));ra=G(Ba,ret[a])/ca;rb=G(Bb,ret[b])/cb
        for i,j in zip(*np.where(ok&(za>2.5)&(ra>1.03))):out.append((g,k,names[i]+('' if i==j else ' + '+names[j]),int(ca[i,j]),100*ra[i,j],za[i,j],int(cb[i,j]),100*rb[i,j],zb[i,j],i,j))
good=[o for o in out if o[8]>2 and o[7]>103]
print('seed',seed,'rules',tot,'| found',len(out),'| later average back',round(sum(o[6]*o[7] for o in out)/max(1,sum(o[6] for o in out)),1),'| held up',len(good),'by bet',dict(collections.Counter(o[1] for o in good)))
if not seed:
    good.sort(key=lambda o:-min(o[5],o[8]));used=[]
    for o in good:
        m=((lg==o[0])|(o[0]=='ALL'))&(B[o[9]]>0)&(B[o[10]]>0)
        if any(q[0]==o[1] and (m&q[1]).sum()>.4*min(m.sum(),q[1].sum()) for q in used):continue
        used.append((o[1],m));p,w,od=bets[o[1]];pos=[(100*(w*od)[m&(seas==z)].mean()) for z in sorted(set(seas)) if (m&(seas==z)).sum()>7]
        print(f'{o[0]:4}{o[1]:6}{o[2]:62} early n{o[3]} back {o[4]:.0f} | later n{o[6]} back {o[7]:.0f} | said {100*p[m].mean():.0f} came {100*w[m].mean():.0f} odds {od[m].mean():.2f} seasons {sum(q>100 for q in pos)}/{len(pos)} minz {min(o[5],o[8]):.1f}')
        if len(used)>=16:break

if seed:sys.exit()
# the rules on trial and what they did to picks of 65%+
C2={k:np.isin(np.arange(n),v) for k,v in C.items()};lg=np.array([r['l'] for r in R]);h,d,a=P.T
G={'mid':((lg=='I2')&(a>=.25)&(a<.4),1),'week':((lg=='I2')&C2['midweek'],1),'new':((lg=='I2')&C2['home mid table']&C2['home new in league'],1),'luck':(C2['away unlucky (shots)']&C2['away price in 2+'],2),'e1':((lg=='E1')&C2['home won last']&(a>=.25)&(a<.33),2)}
al=np.zeros(n,bool)
for k,(m,w) in G.items():
    y=W[m]==w;print(k,m.sum(),y.sum(),f'{100*P[m,w].mean():.1f} {100*y.mean():.1f} back {100*(y*O[m,w]).mean():.1f} odds {O[m,w].mean():.2f} | open price back {100*(y*np.array([r["e"][w] for r in R])[m]).mean():.1f} | without 6-game limits seasons',[f'{z}:{100*(W[m&(seas==z)]==w).mean():.0f}' for z in range(2019,2027)]);al|=m
for nm,i in(('home',0),('away',2)):
    for t in(.65,.8):
        for lab,p,y in(('win',P[:,i],W==i),('notlose',1-P[:,2-i],W!=2-i)):
            for k,m in list((k,g[0]) for k,g in G.items())+[('any rule',al),('no rule',~al)]:
                q=m&(p>=t)
                if q.sum()>=25:print(nm,lab,t,k,q.sum(),f'said {100*p[q].mean():.1f} came {100*y[q].mean():.1f}')
