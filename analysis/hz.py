import sys;sys.path.insert(0,'src')
import numpy as np,json,time
from bt import load
from an import rep,nxt,wdl,ll,te,C,D as LD,cur,h,t,mi,res,nxo,cut
G=load();T0=time.time();assert len(G)>=mi.max()
g1=np.array([e[3] for d in G[:cut] for e in d[4] if e[2]==1]);g2=np.array([e[3] for d in G[:cut] for e in d[4] if e[2]==2]);s1=len(g1)/(len(g1)+len(g2))
K1=[0,5,10,15,20,25,30,35,40,45,47,49,52];K2=[45,50,55,60,65,70,75,80,85,90,92,94,96,98,102]
c1=[s1*(g1>k).mean() for k in K1];c2=[(1-s1)*(g2>k).mean() for k in K2];c1[-1]=c2[-1]=0;c1[0]=s1;c2[0]=1-s1
lf1=lambda m:np.interp(m,K1,c1);lf2=lambda m:np.interp(m,K2,c2)
mass=lambda h,m:np.where(np.asarray(h)==1,lf1(m)+(1-s1),lf2(m))
if __name__=='__main__':print('1H share',round(s1,4),'K1',np.round(c1,4).tolist(),'K2',np.round(c2,4).tolist())
NM=['sh','re','xg','red','ored','red2','ored2','home','fav','str','l-3','l-2','l-1','l1','l2','l3','L-3','L-2','L-1','L0','L1','L2','L3','tl','ll','dl','favL-','favL+']
def feat(L,o,n,nr,done,h,t,red,ored,home,d,xg=0):
    lg=np.log;ex=9.2*L**.6;late=(h==2)*(t>=75);dd=np.clip(d,-3,3);z=(h==1)&(t<15)
    F=[lg((4+n)/(4+ex*done)),np.where(z,0,lg((3+nr)/(3+ex*15/95))),lg((.5+xg)/(.5+L*done)),np.minimum(red,1),np.minimum(ored,1),(red>1)*1.,(ored>1)*1.,home,lg(L/o),lg(L/1.35)]
    F+=[(h==1)*(dd==k)*1. for k in(-3,-2,-1,1,2,3)]+[(h==2)*(dd==k)*1. for k in range(-3,4)]+[late*(d<0)*1.,late*(d>0)*1.,late*(d==0)*1.,lg(L/o)*(d<0),lg(L/o)*(d>0)]
    return np.stack([np.ones(len(L))]+[np.broadcast_to(np.asarray(f,float),L.shape) for f in F],1)
def segs(GG):
    rows=[]
    from an import json as _;XG={'P':.78,'S':.29,'C':.137,'B':.062,'A':.079,'O':.037,'?':.3}
    for d in GG:
        L,ev,go,sh=d[2],d[3],d[4],d[5]
        for hh,a,b in((1,0,52),(2,45,102)):
            gs=sorted((e[3],e[1]) for e in go if e[2]==hh);br=sorted(set(list(range(a,46 if hh==1 else 91,5))+[g[0] for g in gs]+[b]))
            g=[sum(e[1]==i and e[2]<hh for e in go) for i in(0,1)]
            S=[(e[3]+(0 if e[2]==hh else -100),e[1],XG.get(e[4][:1],.1),e[3],e[2]) for e in sh if e[2]<=hh];rd=[(e[3]+(0 if e[2]==hh else -100),e[1]) for e in ev if e[0]=='red-card' and e[2]<=hh]
            for x,y in zip(br,br[1:]):
                k=[sum(1 for q in gs if q[1]==i and x<q[0]<=y) for i in(0,1)]
                n=[0,0];r=[0,0];xx=[0,0]
                for s in S:
                    if s[0]<=x:
                        n[s[1]]+=1;xx[s[1]]+=s[2]
                        if s[3]>x-15 and(s[4]==hh or x<60):r[s[1]]+=1
                R=[sum(1 for q in rd if q[1]==i and q[0]<=x) for i in(0,1)];H=float(mass(hh,x)-mass(hh,y))
                for i in(0,1):rows.append((L[i],L[1-i],n[i],r[i],1-float(mass(hh,x)),hh,x,R[i],R[1-i],float(i==0),g[i]-g[1-i],xx[i],H*L[i],k[i]))
                g=[g[0]+k[0],g[1]+k[1]]
    return np.array(rows)
def fitw(A,b,y,use,l=30):
    U=[0]+[1+NM.index(u) for u in use];X=A[:,U];w=np.zeros(len(U));De=np.eye(len(U))*l;De[0,0]=0
    for _ in range(12):
        mu=b*np.exp(X@w);H=X.T@(X*mu[:,None])+De;w+=np.linalg.solve(H,X.T@(y-mu)-De@w)
    W=np.zeros(len(NM)+1);W[U]=w;return W,np.sqrt(np.diag(np.linalg.inv(H)))
def dp(W,sel,steps=70,G=9):
    """exact-state forward: goals still to come with score effects switching on as goals fall"""
    L=[C[i]['L'][sel] for i in(0,1)];hh,tt=h[sel],t[sel];N=len(hh);ms=mass(hh,tt);d0=LD[0][sel];P=np.zeros((N,G,G));P[:,0,0]=1;df=np.arange(G)[:,None]-np.arange(G)[None,:];nx=np.zeros((N,2));al=np.ones(N)
    stat=[]
    for i in(0,1):
        c,o=C[i],C[1-i];A=feat(L[i],L[1-i],c['n'][sel],c['nr'][sel],1-ms,hh,tt,c['red'][sel],o['red'][sel],float(i==0),np.zeros(N),c['xg'][sel]);k=[0]+[1+NM.index(u) for u in('sh','re','xg','red','ored','red2','ored2','home','fav','str')];stat.append(L[i]*np.exp(A[:,k]@W[k])*(1))
    w=lambda n:W[1+NM.index(n)];lat=mass(2,75)
    fv=np.log(L[0]/L[1])
    for s in range(steps):
        m=ms*(1-(s+.5)/steps);first=m>1-s1;late=m<lat;lam=[]
        for i in(0,1):
            tab=np.zeros((N,7));sg=1 if i==0 else -1
            for k in range(-3,4):tab[:,k+3]=np.where(first,0 if k==0 else w(f'l{k}'),w(f'L{k}')+late*w('tl' if k<0 else 'll' if k>0 else 'dl'))+sg*fv*(w('favL-') if k<0 else w('favL+') if k>0 else 0)
            ld=np.clip(sg*(d0[:,None,None]+df),-3,3).astype(int)+3;lam.append((stat[i]*ms/steps)[:,None,None]*np.exp(np.take_along_axis(tab[:,:,None],ld.reshape(N,-1,1),1).reshape(N,G,G)))
        a0,b0=lam[0][:,0,0],lam[1][:,0,0];nx[:,0]+=al*a0;nx[:,1]+=al*b0;al=al*(1-a0-b0)
        A,B=P*lam[0],P*lam[1];Q=P-A-B;Q[:,1:]+=A[:,:-1];Q[:,-1]+=A[:,-1];Q[:,:,1:]+=B[:,:,:-1];Q[:,:,-1]+=B[:,:,-1];P=Q
    T=d0[:,None,None]+df;W3=np.stack([(P*(T>0)).sum((1,2)),(P*(T==0)).sum((1,2)),(P*(T<0)).sum((1,2))],1)
    return np.clip(np.c_[nx[:,0],al,nx[:,1]],1e-6,1),np.clip(W3,1e-6,1),np.c_[1-P[:,0].sum(1),1-P[:,:,0].sum(1)],P
def score(n,N,W,Q,m=te):
    y=np.c_[C[0]['y']>0,C[1]['y']>0][m];s=-np.where(y,np.log(np.clip(Q,1e-6,1)),np.log(np.clip(1-Q,1e-6,1))).mean();print(f"{n:26} next {ll(N,nxo[m]).mean():.5f}  final {ll(W,res[m]).mean():.5f} acc {(W.argmax(1)==res[m]).mean():.4f}  score {s:.5f}",flush=True)
if __name__=='__main__':
    S=segs(G[:cut]);print('segments',len(S),round(time.time()-T0));A=feat(S[:,0],S[:,1],S[:,2],S[:,3],S[:,4],S[:,5],S[:,6],S[:,7],S[:,8],S[:,9],S[:,10],S[:,11]);np.savez('seg.npz',S=S,A=A)
    rep('SITE NOW',cur);st=['l-3','l-2','l-1','l1','l2','l3','L-3','L-2','L-1','L0','L1','L2','L3']
    M={'state':['red','ored']+st,'state+shots':['sh','re','red','ored']+st,'+xg':['sh','re','xg','red','ored']+st,'+late':['sh','re','xg','red','ored']+st+['tl','ll','dl'],'full':[n for n in NM if n not in('red2','ored2')]}
    for k,u in M.items():
        W,se=fitw(A,S[:,12],S[:,13],u);N,F,Q,P=dp(W,te);score(k,N,F,Q)
    print(' '.join(f'{a}={W[1+NM.index(a)]:.2f}±{e:.2f}' for a,e in zip(['sh']+u[1:],se[1:])),'int',W[0].round(3),round(time.time()-T0))
