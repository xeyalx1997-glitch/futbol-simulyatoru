# New coach, coach's own record, form since the coach came, true rest with cup games. Fit to June 2021, tested after; then together with line-ups
import csv,gzip,sys,collections,datetime as dt,pickle
import numpy as np
sys.path.insert(0,'pipeline');import model as Mo
R=Mo.load();out=Mo.run(R)[0];C2={'IT1':'I1','ES1':'SP1','GB1':'E0','TR1':'T1','PO1':'P1','L1':'D1','NL1':'N1','FR1':'F1','BE1':'B1','GR1':'G1','SC1':'SC0','PL1':'POL','RO1':'ROM','RU1':'RUS','MLS1':'USA','BRA1':'BRA','ARG1':'ARG','DK1':'DEN','A1':'AUT','C1':'SUI','NO1':'NOR','SE1':'SWE'}
by=collections.defaultdict(list)
for i,r in enumerate(R):
    if r[0].year>=2012:by[r[1],r[0]].append(i)
T=[g for g in csv.DictReader(gzip.open('tm/games.csv.gz','rt')) if g['home_club_goals'] and g['away_club_goals']];T.sort(key=lambda g:g['date'])
vote=collections.defaultdict(collections.Counter);near=lambda g:[i for k in(0,-1,1) for i in by.get((C2[g['competition_id']],dt.date.fromisoformat(g['date'])+dt.timedelta(k)),[])] if g['competition_id'] in C2 else []
for g in T:
    for i in near(g):
        if (R[i][4],R[i][5])==(int(g['home_club_goals']),int(g['away_club_goals'])):vote[g['home_club_id']][R[i][2]]+=1;vote[g['away_club_id']][R[i][3]]+=1
nm={k:v.most_common(1)[0][0] for k,v in vote.items() if v.most_common(1)[0][1]>=5}
hist=collections.defaultdict(list);days=collections.defaultdict(list);coach=collections.defaultdict(lambda:[0.,0]);F={};W={};used=set()
def before(c,m,D):
    h=hist[c];old=bool(h) and m in h[-12:];k=0
    for q in reversed(h):
        if q==m:k+=1
        else:break
    known=len(h)>=15;first=len(h)==k   # first: same coach since our data starts
    sp=k if (known and not first) else 99
    if known and k==0 and old:sp=99   # one-match stand-in returning
    dd=days[c];rest=(D-dd[-1]).days if dd else 99;load=sum((D-x).days<=14 for x in dd[-8:]);cq=coach[m];z=S[c]
    return [float(sp<5),float(5<=sp<12),cq[0]/(cq[1]+40),(z[0]/(z[1]+15) if sp<15 and z[1] else 0.),float(rest<=3),float(load>=4)],sp
S=collections.defaultdict(lambda:[0.,0])
for g in T:
    D=dt.date.fromisoformat(g['date']);ids=(g['home_club_id'],g['away_club_id']);mm=(g['home_club_manager_name'],g['away_club_manager_name']);k=None
    if ids[0] in nm and ids[1] in nm:
        c=[i for i in near(g) if R[i][2]==nm[ids[0]] and R[i][3]==nm[ids[1]] and i not in used];k=c[0] if c else None
    f=[before(c,m,D) for c,m in zip(ids,mm)]
    if k is not None:used.add(k);F[k]=[f[0][0],f[1][0]];W[k]=(f[0][1],f[1][1]);e=(R[k][4]-R[k][5])-(out[k][0]-out[k][1])
    for s,(c,m) in enumerate(zip(ids,mm)):
        if not m:continue
        if hist[c] and hist[c][-1]!=m:S[c]=[0.,0]
        hist[c].append(m);days[c].append(D)
        if k is not None:v=e*(1-2*s);coach[m][0]+=v;coach[m][1]+=1;S[c][0]+=v;S[c][1]+=1
pickle.dump((F,W),open('mesqci.pkl','wb'))
M=np.array(sorted(k for k in F if out[k][2]>=8 and R[k][0].year>=2014));X=np.array([F[k] for k in M]);w=np.array([W[k] for k in M]);G=np.array([R[i][4:6] for i in M],float);O=np.array([out[i][:2] for i in M]);print('games matched',len(F),'used',len(M),'coach changes seen',int((w==0).sum()))
print('--- after a new coach: goal difference per match against the forecast, points against forecast')
P=Mo.probs(O[:,0],O[:,1],-.06)[0]
for a,b in((0,1),(1,5),(5,10),(10,20),(20,99)):
    v=[];q=[]
    for s in(0,1):
        z=(w[:,s]>=a)&(w[:,s]<b);sg=1-2*s;v+=list(sg*((G[z,0]-G[z,1])-(O[z,0]-O[z,1])));win=(G[z,s]>G[z,1-s])*1.;q+=list(win-P[z,2*s])
    v,q=np.array(v),np.array(q);print(f'match {a+1}-{b}: n {len(v):5} goals {v.mean():+.3f} ±{1.96*v.std()/len(v)**.5:.3f} | wins vs forecast {q.mean()*100:+.1f} ±{196*q.std()/len(q)**.5:.1f} points of %')
src=open('heyet.py').read();fn=src[src.index('def mixo'):src.index("if __name__")]
y=np.where(G[:,0]>G[:,1],0,np.where(G[:,0]==G[:,1],1,2));n=len(M)
def setup(M_,G_,O_,tr_):
    global G,O,y,od,ho,tr,n
    G,O,tr,n=G_,O_,tr_,len(M_);y=np.where(G[:,0]>G[:,1],0,np.where(G[:,0]==G[:,1],1,2));od=[R[i][8] for i in M_];ho=np.array([o is not None for o in od])
exec(fn);setup(M,G,O,np.array([R[i][0]<dt.date(2021,7,1) for i in M]))
table(X,[('yeni mesqci (1-5, 6-12)',[0,1]),('mesqcinin oz tarixcesi',[2]),('mesqciden sonraki forma',[3]),('istirahet+siklik, kubokla',[4,5]),('hamisi',list(range(6)))])
print('=== only matches of a coach in the first 12 matches');table(X,[('hamisi',list(range(6)))],use0=(w<12).any(1))
XH,MH,_,OH,GH,_,_=pickle.load(open('heyet.pkl','rb'));k=np.array([i in F for i in MH]);X2=np.concatenate([XH[k],np.array([F[i] for i in MH[k]])],2);m=k.sum();print('=== line-ups AND coach together');setup(MH[k],GH[k],OH[k],np.arange(m)<int(m*.6));table(X2,[('heyet uzaqligi (indi var)',[0]),('+ mesqci',[0,7,8,9,10]),('+ yeni oyuncu',[0,3]),('hamisi',list(range(13)))])
