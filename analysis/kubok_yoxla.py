# Cups between clubs and national teams: every past-record figure on the page, and the old methods on the same matches.
# Usage: python3 analysis/kubok_yoxla.py DIR TARIX.json INTL.csv MATCHES.csv [OUT.json]
#   DIR: football-data.co.uk files as for bazar_yoxla.py; TARIX: python3 pipeline/kubok.py --tarix 2019 2026 TARIX.json espn.json;
#   INTL: results of national teams (run.sh, data/intl.csv); MATCHES: Club-Football-Match-Data (club Elo, data/matches.csv)
# "own": only what was known 8 days before the match, its own prices not out yet; "odds": the last prices before kick-off. Tuned on seasons
# before July 2023 (national teams: before 2024); clubs are tested from July 2023, national teams from January 2024. 90-minute scores.
import sys,os,glob,json,csv,bisect,collections,datetime as dt;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pipeline'))
import numpy as np;from bazar import *
GAP=int(os.environ.get('GAP',8));ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');ES=json.load(open(ROOT+'/espn.json'));M=json.load(open(sys.argv[2]));CM=cups(M,ES);comp={(k[0],k[2],k[3]):m[1] for k,m in zip(CM,[m for m in M if m[1] in {v[0] for v in ES['cup'].values()}])}
D={(k[0].toordinal(),*k[2:4]) for k in CM if k[1] in 'np'};OLD=[]
for x in csv.DictReader(open(sys.argv[3])):
    if not('1990'<x['date'] and x['home_score'].isdigit() and x['away_score'].isdigit()):continue
    d=dt.date.fromisoformat(x['date']);h,a=x['home_team'],x['away_team'];g='p' if x['tournament']=='Friendly' else 'n';OLD.append((d,g,h,a,int(x['home_score']),int(x['away_score']),x['neutral']=='TRUE'))
    if not any((d.toordinal()+i,*p) in D for i in(-1,0,1) for p in((h,a),(a,h))):CM.append((d,g,h,a,*OLD[-1][4:6],None,None,int(x['neutral']=='TRUE')))
CM.sort(key=lambda k:k[:4]);R=sorted(rows(sorted(glob.glob(sys.argv[1]+'/*.csv')),dt.date(2017,7,1)),key=lambda r:(r[0],r[1],r[2]))
# ---- the old methods. Clubs of different leagues: club Elo; same league: that league's rating. National teams: goals alone, home edge in every match
EL=collections.defaultdict(list)
for x in csv.DictReader(open(sys.argv[4])):
    for s in('Home','Away'):
        if x[s+'Elo']:EL[CTRY.get(x['Division'],x['Division'])+'/'+SAME.get(x[s+'Team'].strip(),x[s+'Team'].strip())].append((x['MatchDate'],float(x[s+'Elo'])))
for v in EL.values():v.sort()
def elo(k,d):
    v=EL.get(k,[]);i=bisect.bisect_left(v,(d.isoformat(),))-1;return v[i][1] if i>=0 and (d-dt.date.fromisoformat(v[i][0])).days<120 else None
def oldclub(r,L,T):
    a,b=elo(r[2],r[0]),elo(r[3],r[0]);x,z=T[r[2]],T[r[3]]
    if x[4]==z[4]!='X':m,h=L[x[4]][:2];s=h+x[2]+x[0]-z[0];t=m+x[1]+z[1];return math.exp((t+s)/2),math.exp((t-s)/2)
    return (math.exp(min(1.9,.3687+.7549*(a-b)/400)),math.exp(min(1.9,.1168-.7549*(a-b)/400))) if a and b else None
def oldnational():
    Q_={};o={}
    for d,g,h,a,gh,ga,nt in sorted(OLD,key=lambda r:r[0]):
        A,B=(Q_.setdefault(t,[0,0,0]) for t in(h,a));v=0 if nt else .18;u=lambda v:(math.exp(min(1.9,.2+v+A[0]-B[1])),math.exp(min(1.9,.2-v+B[0]-A[1])));o[(d,h,a)]=(*u(.18),min(A[2],B[2]));x,y=u(v);w=(.8 if g=='p' else 1)*.04;e,f=min(gh,6)-x,min(ga,6)-y
        for q,s,r in((A,e,f),(B,f,e)):k=w*(1+2*math.exp(-q[2]/15));q[0]+=k*s;q[1]-=k*r;q[2]+=1
    return o
ON=oldnational()
def dc(u,v,r=-.05):
    u,v=np.array(u),np.array(v);P=np.exp(K*np.log(u[:,None])-u[:,None]-LF)[:,:,None]*np.exp(K*np.log(v[:,None])-v[:,None]-LF)[:,None,:];P[:,0,0]*=1-u*v*r;P[:,0,1]*=1+u*r;P[:,1,0]*=1+v*r;P[:,1,1]*=1-r;return P/P.sum((1,2),keepdims=True)
# ---- forecasts
T,L,Z,N={},{},{},{};F=[];p=q=0;FROM={'c':dt.date(2023,7,1),'n':dt.date(2024,1,1)}
for r in CM:
    w='n' if r[1] in 'np' else 'c'
    if r[0]<FROM[w] or r[4] is None:continue
    i,j=p,q;lim=r[0]-dt.timedelta(days=GAP)
    while i<len(R) and R[i][0]<=lim:i+=1
    while j<len(CM) and CM[j][0]<=lim:j+=1
    if i>p or j>q:run(R[p:i],T,L,CM[q:j],Z,N);p,q=i,j
    d=r[0].toordinal()
    if w=='n':
        x,z=N.get(r[2]),N.get(r[3])
        if not x or not z or min(x[2],z[2])<20:continue
        s=facing(x,z,r[8],r[1]=='p');o=ON.get((r[0],r[2],r[3])) or ON.get((r[0]-dt.timedelta(days=1),r[2],r[3]));gr=r[1];o=o and o[:2]
    else:
        x,z=T.get(r[2]),T.get(r[3])
        if not x or not z or any(s[3]<(3 if s[4]=='X' else 5) or s[4]!='X' and d-s[5]>150 for s in(x,z)):continue
        for s in(x,z):
            if s[4]!='X':Z.setdefault(s[4],[GAP0.get(s[4],-1.),0.,0])
        gr=kind(r[1],x,z) if 'X' not in(x[4],z[4]) else 'x';s=between(kind(r[1],x,z),x,z,L,Z,r[8],d);o=oldclub(r,L,T)
    F.append((r,gr,math.exp((s[1]+s[0])/2),math.exp((s[1]-s[0])/2),o,comp.get((r[0],r[2],r[3]))))
g=np.array([f[1] for f in F]);H,A=(np.array([f[0][k] for f in F]) for k in(4,5));y=np.where(H>A,0,np.where(H==A,1,2));has=np.array([f[0][6] is not None for f in F]);was=np.array([f[4] is not None for f in F]);slug=np.array([f[5] or '' for f in F])
tab=lambda u,v:np.concatenate([table(u[k:k+6000],v[k:k+6000]) for k in range(0,len(u),6000)])
TB={'own':tab(np.array([f[2] for f in F]),np.array([f[3] for f in F])),'odds':tab(np.exp([f[0][6] or 0 for f in F]),np.exp([f[0][7] or 0 for f in F]))}
nat=np.isin(g,['n','p']);ou=np.array([f[4] or(1.3,1.2) for f in F]);TB['old']=np.where(nat[:,None,None],dc(ou[:,0],ou[:,1]),tab(ou[:,0],ou[:,1]))
def line(t,z,ks):
    if z.sum()<40:return
    print(f'--- {t}: {z.sum()} matches')
    for k in ks:
        P_=wdl(TB[k][z]);yy=y[z];mx=P_.max(1);hit=P_.argmax(1)==yy;ll=-np.log(P_[np.arange(len(yy)),yy]).mean();b=mx>=.65;P2=1-np.minimum(P_[:,0],P_[:,2]);nl=np.where(P_[:,0]>=P_[:,2],yy<2,yy>0);v=P2>=.8;ov=over(TB[k][z]);u=(H+A)[z]>2
        print(f'    {k:4} right {hit.mean()*100:.1f} loss {ll:.4f} | 65%+ {b.sum()}: said {mx[b].mean()*100:.1f} came {hit[b].mean()*100:.1f} | does not lose 80%+ {v.sum()}: said {P2[v].mean()*100:.1f} came {nl[v].mean()*100:.1f} | over 2.5 loss {-np.log(np.where(u,ov,1-ov)).mean():.4f}')
al=('old','own','odds');cl=~nat&(g!='f');uefa=np.char.startswith(slug.astype(str),'uefa')
line('clubs of different leagues, club Elo known',has&was&np.isin(g,['u','d','a']),al);line('  of them Champions, Europa, Conference League',has&was&(g=='u'),al);line('  of them cups of one country',has&was&(g=='d'),al);line('cup matches of one league',has&(g=='s'),al)
line('different leagues, club Elo unknown (no forecast before)',has&~was&np.isin(g,['u','d','a']),al[1:]);line('a club from outside our leagues (no forecast before)',has&(g=='x'),al[1:]);line('all cups, with prices',has&cl,al[1:]);line('all cups, prices or not',cl,al[1:2]);line('friendlies of clubs',has&(g=='f'),al[1:])
line('national teams, with prices',has&nat&was,al);line('  competitive',has&nat&was&(g=='n'),al);line('  friendlies',has&nat&was&(g=='p'),al);line('  neutral ground',has&nat&was&np.array([f[0][8]>0 for f in F]),al);line('national teams without prices',~has&nat&was,al[:2])
MK={'1':lambda i,j:i>j,'2':lambda i,j:i<j,'1X':lambda i,j:i>=j,'X2':lambda i,j:i<=j,'12':lambda i,j:i!=j,'o1':lambda i,j:i+j>1,'u4':lambda i,j:i+j<5,'hs':lambda i,j:i>0,'as':lambda i,j:j>0,'h2':lambda i,j:i<3,'a2':lambda i,j:j<3}
r3=lambda v:round(float(v),3);ev={};HIST={}
BAND={'w':('1','2'),'nl':('1X','X2'),'t':('hs','as'),'o15':(lambda i,j:i+j>1,),'o25':(lambda i,j:i+j>2,),'o35':(lambda i,j:i+j>3,),'b':(lambda i,j:(i>0)&(j>0),),'u25':(lambda i,j:i+j<3,),'u35':(lambda i,j:i+j<4,)}
for nm,z0 in(('cup',cl),('nat',nat)):
    e={}
    for k,z in(('own',z0),('odds',z0&has)):
        T_=TB[k][z];P_=wdl(T_);yy=y[z];mx=P_.max(1);hit=P_.argmax(1)==yy;rel=[];h,a=H[z],A[z];n=int(z.sum());P2=1-np.minimum(P_[:,0],P_[:,2]);nl=np.where(P_[:,0]>=P_[:,2],yy<2,yy>0)
        for lo,hi in((.33,.4),(.4,.45),(.45,.5),(.5,.55),(.55,.6),(.6,.65),(.65,.7),(.7,.75),(.75,.8),(.8,1)):q=(mx>=lo)&(mx<hi);rel.append([lo,hi,int(q.sum()),r3(mx[q].mean()),r3(hit[q].mean())])
        top=np.argsort(-T_.reshape(n,-1),1)[:,:3];s=(mx>=.67)&(P_.argmax(1)!=1);v=P2>=.8;mk={}
        for m,f_ in MK.items():w=T_[:,f_(I,J)].sum(1);q=w>=.9;mk[m]=[int(q.sum()),r3(f_(h,a)[q].mean()) if q.any() else None,r3(w[q].mean()) if q.any() else None]
        e[k]=dict(n=n,acc=r3(hit.mean()),rel=rel,s3=r3((top==(np.minimum(h,10)*11+np.minimum(a,10))[:,None]).any(1).mean()),strong=[int(s.sum()),r3(hit[s].mean())],nl=[int(v.sum()),r3(nl[v].mean())],mk=mk);o={}
        for b,fs in BAND.items():
            w=np.concatenate([T_[:,(MK.get(f_) if isinstance(f_,str) else f_)(I,J)].sum(1) for f_ in fs]);t=np.concatenate([(MK.get(f_) if isinstance(f_,str) else f_)(h,a) for f_ in fs]);r=np.round(w*100);o[b]=[(int(q.sum()),round(w[q].mean()*100),round(t[q].mean()*100)) for lo,hi in((50,65),(65,80),(80,101)) for q in[(r>=lo)&(r<hi)] if q.sum()>=60]
        HIST[nm+' '+k]=o
    # the page reads: rel, mk, s3, acc without odds; relo, mko, s3o, oddacc with odds
    a,b=e['own'],e['odds'];ev[nm]=dict(n=a['n'],acc=a['acc'],rel=a['rel'],s3=a['s3'],mk=a['mk'],no=b['n'],oddacc=b['acc'],relo=b['rel'],s3o=b['s3'],mko=b['mk'],strong=dict(odds=b['strong'],own=a['strong']),nl=[b['nl'],a['nl']])
    print(nm,{q:w for q,w in ev[nm].items() if q not in('rel','relo')})
    for k,v in e.items():print('   ',k,'said/came',' '.join(f'{x[3]*100:.0f}/{x[4]*100:.0f} ({x[2]})' for x in v['rel']))
for k,o in HIST.items():print(k,{b:' '.join(f'{x[1]}/{x[2]}({x[0]})' for x in v) for b,v in o.items()})
print("sual.js HIST: "+",".join(f"{nm}{t}:{{"+",".join(f"{b}:[{','.join(str(x[2]) for x in v)}]" for b,v in HIST[nm+" "+k].items())+"}" for nm in("cup","nat") for t,k in(("od","odds"),("ow","own"))))
if os.environ.get('SECIM'):
    import secim;fin=np.where(has[:,None,None],TB['odds'],TB['own']);secim.save(os.environ['SECIM'],cup_own=(TB['own'][cl],H[cl],A[cl]),cup_final=(fin[cl],H[cl],A[cl]),nat_own=(TB['own'][nat],H[nat],A[nat]),nat_final=(fin[nat],H[nat],A[nat]))
if len(sys.argv)>5:json.dump(ev,open(sys.argv[5],'w'))
