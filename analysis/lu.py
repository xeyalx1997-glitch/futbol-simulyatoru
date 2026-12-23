import sys;sys.path.insert(0,'src')
import json,glob,os,datetime as dt,numpy as np,collections
from model import load,run,probs,ll
ID=json.load(open('web/espn.json'))['teams']
R=load();ix={}
for v in(True,):out,_,_=run(R,venue=v)
for i,r in enumerate(R):
    if r[0].year>=2023:ix.setdefault((r[2],r[3]),[]).append((r[0],i))
cl=lambda p:None if not p or p=='SUB' else 'G' if p=='G' else 'D' if p[0:2] in('CD','LB','RB','SW','D','WB') or p.endswith('B') else 'F' if p[:1]=='F' or p.startswith(('CF','LF','RF','ST')) or p in('LW','RW') else 'M'
ms=[]
for f in glob.glob('h3/*.json'):
    i=os.path.basename(f);g='h2/'+i
    if os.path.exists(g):
        a=json.load(open(g));ms.append((a['date'],a,json.load(open(f))))
ms.sort(key=lambda z:z[0]);H=collections.defaultdict(list);pos={};X=[];M=[]
def miss(tid,ro):
    h=H[tid][-10:];xi={p[0] for p in ro if p[2]}
    if len(h)<6 or len(xi)!=11:return
    st=collections.Counter(p for m in h for p in m[0]);n=len(h);gs=collections.Counter();tot=0
    for m in H[tid][-20:]:
        for p,v in m[1].items():gs[p]+=v;tot+=v
    out=[p for p,c in st.items() if c/n>=.6 and p not in xi]
    att=sum(gs[p] for p in out)/max(tot,8);key=[p for p in out if gs[p]>=.18*max(tot,8)]
    cont=sum(st[p]/n for p in xi)/max(1e-9,sum(sorted((c/n for c in st.values()),reverse=True)[:11]))
    return [att,sum(pos.get(p)=='G' for p in out),sum(pos.get(p)=='D' for p in out),sum(pos.get(p)in('M','F') for p in out),len(out),1-cont,len(key)]
for d,a,l in ms:
    ids=[str(x) for x in a['id']];z=[miss(t,l.get(t,[])) for t in ids]
    for t in ids:
        ro=l.get(t,[])
        for p in ro:
            c=cl(p[1])
            if c:pos[p[0]]=c
        if sum(p[2] for p in ro)==11:H[t].append(({p[0] for p in ro if p[2]},{p[0]:p[4]+.5*p[5] for p in ro if p[4] or p[5]}))
    if None in z:continue
    u,v=ID.get(ids[0]),ID.get(ids[1])
    if not u or not v:continue
    D=dt.date.fromisoformat(d[:10]);c=[i for q,i in ix.get((u[1],v[1]),[]) if abs((q-D).days)<=1]
    if c and out[c[0]][2]>=8:X.append(z[0]+z[1]);M.append(c[0])
X=np.array(X,float);M=np.array(M);n=len(M);print('matches',n,'avg missing',X[:,4].mean().round(2),'goal share',X[:,0].mean().round(3),'GK out',X[:,1].mean().round(3))
O=np.array([out[i][:2] for i in M]);G=np.array([R[i][4:6] for i in M],float);y=np.where(G[:,0]>G[:,1],0,np.where(G[:,0]==G[:,1],1,2));od=[R[i][8] for i in M];ho=np.array([o is not None for o in od])
def mixo(O):
    L=O.copy();idx=np.where(ho)[0];s=O[idx].sum(1);P=probs(O[idx,0],O[idx,1],-.06)[0];B=1/np.array([od[i] for i in idx]);B/=B.sum(1,keepdims=True);g=.25*(P[:,0]-P[:,2])+.75*(B[:,0]-B[:,2]);lo=np.full(len(idx),-3.);hi=-lo
    for _ in range(20):
        z=(lo+hi)/2;a=s/(1+np.exp(-z));p=probs(a,s-a,-.06)[0];m=p[:,0]-p[:,2]<g;lo=np.where(m,z,lo);hi=np.where(m,hi,z)
    L[idx,0]=a;L[idx,1]=s-a;return L
cut=int(n*.7);tr=np.arange(n)<cut;N=['int','ownGoalShare','ownMid/Att','oppGK','oppDef','ownCont','oppCont']
def F(c):
    A=X[:,:7],X[:,7:];r=[]
    for i in(0,1):o,p=A[i],A[1-i];r.append(np.c_[np.ones(n),o[:,0],o[:,3],p[:,1],p[:,2],o[:,5],p[:,5]][:,c])
    return r
for nm,O2 in(('model only',O),('with bookmaker odds',mixo(O))):
    use=np.ones(n,bool) if nm[0]=='m' else ho
    print('==',nm,use.sum());print('  no lineup    ',ll(probs(O2[:,0],O2[:,1],-.06)[0][use&~tr],y[use&~tr]).round(5),(probs(O2[:,0],O2[:,1],-.06)[0].argmax(1)==y)[use&~tr].mean().round(4))
    for tag,c in(('goal share',[0,1]),('missing by line',[0,1,2,3,4]),('continuity',[0,5,6]),('all',list(range(7)))):
        f=F(c);t=use&tr;A=np.r_[f[0][t],f[1][t]];b=np.r_[O2[t,0],O2[t,1]];g=np.r_[G[t,0],G[t,1]];w=np.zeros(len(c));De=np.eye(len(c))*10;De[0,0]=0
        for _ in range(12):mu=b*np.exp(A@w);HH=A.T@(A*mu[:,None])+De;w+=np.linalg.solve(HH,A.T@(g-mu)-De@w)
        se=np.sqrt(np.diag(np.linalg.inv(HH)));w0=w.copy();T=use&~tr;e=[O2[:,i]*np.exp(f[i]@w0) for i in(0,1)];P=probs(e[0],e[1],-.06)[0]
        print(f'  {tag:14}',ll(P[T],y[T]).round(5),(P.argmax(1)==y)[T].mean().round(4),' '.join(f'{N[k]}={a:.2f}±{s:.2f}' for k,a,s in zip(c,w,se)))
print('--- final symmetric form: usual-XI distance')
rng=np.random.default_rng(1)
for nm,O2,use in(('model only',O,np.ones(n,bool)),('with odds',mixo(O),ho)):
    a,b=X[:,5],X[:,12];f=[a-b,b-a]
    def fit1(t):
        A=np.r_[f[0][t],f[1][t]];B=np.r_[O2[t,0],O2[t,1]];g=np.r_[G[t,0],G[t,1]];B=B*g.sum()/B.sum();w=0.
        for _ in range(20):mu=B*np.exp(A*w);w+=(A@(g-mu))/(A*A@mu)
        return w,1/np.sqrt(A*A@mu)
    w,s=fit1(use&tr);T=np.where(use&~tr)[0];p0=probs(O2[T,0],O2[T,1],-.06)[0];p1=probs(O2[T,0]*np.exp(f[0][T]*w),O2[T,1]*np.exp(f[1][T]*w),-.06)[0]
    dl=-np.log(p0[np.arange(len(T)),y[T]])+np.log(p1[np.arange(len(T)),y[T]]);bs=[dl[rng.integers(0,len(T),len(T))].mean() for _ in range(2000)];big=np.abs(f[0][T])>np.quantile(np.abs(f[0][T]),.8)
    print(nm,'coef',round(w,3),'±',round(s,3),'gain',dl.mean().round(5),'95%',np.percentile(bs,[2.5,97.5]).round(5),'acc',(p0.argmax(1)==y[T]).mean().round(4),(p1.argmax(1)==y[T]).mean().round(4),'top20% diff gain',dl[big].mean().round(5),'all-data coef',np.round(fit1(use),3))
print('dist percentiles',np.percentile(X[:,5],[5,25,50,75,95]).round(3),'n',n,'test',len(T))
