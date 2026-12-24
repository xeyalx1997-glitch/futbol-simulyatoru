# Line-up, main scorer, keeper, newcomers, player ratings, rest: what each adds to the pre-match forecast. Fit on the first 60%, tested on the last 40%
import sys,json,glob,os,datetime as dt,collections,pickle
import numpy as np
sys.path.insert(0,'pipeline');import model as Mo
R=Mo.load();out=Mo.run(R)[0];ID=json.load(open('espn.json'))['teams'];ix={}
for i,r in enumerate(R):
    if r[0].year>=2023:ix.setdefault((r[2],r[3]),[]).append((r[0],i))
ms=[]
for f in glob.glob('h3/*.json'):
    b=os.path.basename(f)
    if os.path.exists('h2/'+b):
        a=json.load(open('h2/'+b));ms.append((a['date'],a,json.load(open(f))))
ms.sort(key=lambda z:z[0]);H=collections.defaultdict(list);PR=collections.defaultdict(lambda:[0.,0]);GK={}
def feat(t,ro,D):
    h=H[t][-10:];xi={p[0] for p in ro if p[2]}
    if len(h)<8 or len(xi)!=11:return
    st=collections.Counter(p for m in h for p in m[1]);n=len(h);gs=collections.Counter();tot=0
    for m in H[t][-25:]:
        for p,v in m[2].items():gs[p]+=v;tot+=v
    act={p for m in H[t][-15:] for p in m[1]};top=[p for p,_ in gs.most_common(8) if p in act]
    sc=1. if top and gs[top[0]]>=.2*max(tot,10) and top[0] not in xi else 0.;gk=next((p[0] for p in ro if p[2] and p[1]=='G'),None);ug=collections.Counter(m[3] for m in h).most_common(1)[0]
    kg=1. if ug[1]/n>=.6 and gk!=ug[0] else 0.;al=collections.Counter(p for m in H[t][-40:] for p in m[1]);newc=sum(al[p]<=2 for p in xi)/11 if len(H[t])>=20 else 0.
    cont=1-sum(st[p]/n for p in xi)/max(1e-9,sum(sorted((c/n for c in st.values()),reverse=True)[:11]))
    rt=lambda p:PR[p][0]/(PR[p][1]+15);use=sum(rt(p)*c for p,c in st.items())/sum(st.values());q=sum(rt(p) for p in xi)/11-use
    rest=min(10,(D-h[-1][0]).days);return[cont,sc,kg,newc,q,1. if rest<=3 else 0.,float(rest>=9)]
X=[];M=[];TT=[]
for d,a,l in ms:
    D=dt.date.fromisoformat(d[:10]);ids=[str(x) for x in a['id']];z=[feat(t,l.get(t,[]),D) for t in ids];u,v=ID.get(ids[0]),ID.get(ids[1]);k=None
    if u and v:
        c=[i for q,i in ix.get((u[1],v[1]),[]) if abs((q-D).days)<=1];k=c[0] if c else None
    if k is not None:e=(R[k][4]-R[k][5])-(out[k][0]-out[k][1])
    for s,t in enumerate(ids):
        ro=l.get(t,[]);xi={p[0] for p in ro if p[2]}
        if len(xi)==11:
            H[t].append((D,xi,{p[0]:p[4]+.5*p[5] for p in ro if p[4] or p[5]},next((p[0] for p in ro if p[2] and p[1]=='G'),None)))
            if k is not None:
                for p in xi:PR[p][0]+=e*(1-2*s);PR[p][1]+=1
    if k is not None and None not in z and out[k][2]>=8:X.append(z);M.append(k);TT.append((d,ids))
X=np.array(X);M=np.array(M);n=len(M);tr=np.arange(n)<int(n*.6);O=np.array([out[i][:2] for i in M]);G=np.array([R[i][4:6] for i in M],float);y=np.where(G[:,0]>G[:,1],0,np.where(G[:,0]==G[:,1],1,2));od=[R[i][8] for i in M];ho=np.array([o is not None for o in od])
pickle.dump((X,M,TT,O,G,y,od),open('heyet.pkl','wb'))
print('matches',n,'test',(~tr).sum(),TT[int(n*.6)][0][:10],'on')
N=['heyet uzaqligi','esas qolcu yox','esas qapici yox','yeni oyuncular','oyuncu reytinqi','istirahet <=3','istirahet 9+']
for j in(1,2,5):
    for nm,s in(('own',0),('opp',1)):
        g=np.r_[G[:,0],G[:,1]];e=np.r_[O[:,0],O[:,1]];z=np.r_[X[:,s,j],X[:,1-s,j]]>0;r=lambda q:g[q].sum()/e[q].sum();print(f'{N[j]:16} {nm}: n {z.sum():5} goals vs forecast {r(z)/r(~z)*100-100:+.1f}% ±{196/g[z].sum()**.5:.1f}')
def mixo(O):
    L=O.copy();i=np.where(ho)[0];s=O[i].sum(1);P=Mo.probs(O[i,0],O[i,1],-.06)[0];B=1/np.array([od[k] for k in i]);B/=B.sum(1,keepdims=True);g=.25*(P[:,0]-P[:,2])+.75*(B[:,0]-B[:,2]);lo=np.full(len(i),-3.);hi=-lo
    for _ in range(20):z=(lo+hi)/2;a=s/(1+np.exp(-z));p=Mo.probs(a,s-a,-.06)[0];m=p[:,0]-p[:,2]<g;lo=np.where(m,z,lo);hi=np.where(m,hi,z)
    L[i,0]=a;L[i,1]=s-a;return L
def fit(Z,O2,t,l2=8.):
    # one symmetric effect per feature: raises own goals as it lowers the opponent's
    f=Z[:,0]-Z[:,1];sd=f[t].std(0)+1e-9;f=f/sd;A=np.r_[np.c_[np.ones(t.sum()),f[t]],np.c_[np.ones(t.sum()),-f[t]]];b=np.r_[O2[t,0],O2[t,1]];g=np.r_[G[t,0],G[t,1]];w=np.zeros(A.shape[1]);De=np.eye(len(w))*l2;De[0,0]=0
    for _ in range(12):mu=b*np.exp(A@w);HH=A.T@(A*mu[:,None])+De;w+=np.linalg.solve(HH,A.T@(g-mu)-De@w)
    return O2[:,0]*np.exp(w[0]+f@w[1:]),O2[:,1]*np.exp(w[0]-f@w[1:]),w[1:]/np.sqrt(np.diag(np.linalg.inv(HH)))[1:]
def table(X,sets,use0=None):
    for nm,O2,use in(('model only',O,np.ones(n,bool)),('with odds (as the site does)',mixo(O),ho)):
        if use0 is not None:use=use&use0
        T=use&~tr;ri=np.arange(T.sum());z0=fit(X[:,:,:1]*0,O2,use&tr);p0=Mo.probs(z0[0],z0[1],-.06)[0][T];s=p0.max(1)>=.65;h=p0.argmax(1)==y[T];print(f'== {nm}: test {T.sum()} | now right {h.mean()*100:.2f} logloss {Mo.ll(p0,y[T]):.4f} | 65+ n {s.sum()} right {h[s].mean()*100:.1f}')
        for tag,c in sets:
            a,b,t=fit(X[:,:,c],O2,use&tr);p=Mo.probs(a,b,-.06)[0][T];d=np.log(p0[ri,y[T]])-np.log(p[ri,y[T]]);s=p.max(1)>=.65;h=p.argmax(1)==y[T];print(f'  {tag:26} right {h.mean()*100:.2f} logloss change {d.mean():+.5f} ±{1.96*d.std()/len(d)**.5:.5f} | 65+ n {s.sum()} right {h[s].mean()*100:.1f} | strength',np.round(t,1))
if __name__=='__main__':table(X,[(N[j],[j]) for j in range(5)]+[('istirahet',[5,6]),('hamisi',list(range(7))),('uzaqliq+reytinq',[0,4])])
