import sys;sys.path.insert(0,'src')
from hz import *
import hz,an
Z=np.load('seg.npz');S,A=Z['S'],Z['A'];st=['l-3','l-2','l-1','l1','l2','l3','L-3','L-2','L-1','L0','L1','L2','L3']
core=['sh','re','xg','red','ored','red2','ored2']+st+['tl','ll','dl'];
W,se=fitw(A,S[:,12],S[:,13],core)
# anchor: pre-match rates x1.035 (bias of odds-only rates in training), each team's opening expectation equals its pre-match rate
orig=[C[i]['L'].copy() for i in(0,1)]
def anchored(W,scale,noxg=False):
    z=te&(h==1)&(t==0);L0=[orig[i]*scale for i in(0,1)];W0=W.copy();W0[0]=0;keep=[]
    for i in(0,1):C[i]['L']=L0[i].copy()
    k=[np.ones(z.sum()),np.ones(z.sum())]
    for _ in range(2):
        for i in(0,1):
            f=np.ones(len(t));f[te]=k[i][(mi[te]-mi[te].min()).astype(int)];C[i]['L']=L0[i]*f
        *_,P=dp(W0,z);G=P.shape[1];e=[(P.sum(2)*np.arange(G)).sum(1),(P.sum(1)*np.arange(G)).sum(1)]
        for i in(0,1):k[i]*=L0[i][z]/e[i]
    for i in(0,1):
        f=np.ones(len(t));f[te]=k[i][(mi[te]-mi[te].min()).astype(int)];C[i]['L']=L0[i]*f
    sv=[C[i]['xg'].copy() for i in(0,1)]
    if noxg:
        for i in(0,1):C[i]['xg']=.115*C[i]['n']
    r=dp(W0,te)
    for i in(0,1):C[i]['L']=orig[i].copy();C[i]['xg']=sv[i]
    print('anchor k',k[0].mean().round(3),k[1].mean().round(3));return r
tr0=(~te)&(h==1)&(t==0);sc=sum((C[i]['y'][tr0]).sum() for i in(0,1))/sum(C[i]['L'][tr0].sum() for i in(0,1));print('prior scale',sc)
def base_ll():
    N=nxt(*cur);F=wdl(cur[0],cur[1],LD[0]);return N[te],F[te]
N0,F0=base_ll();q=[np.array(cur[i])*sc for i in(0,1)];N1,F1=nxt(*q)[te],wdl(q[0],q[1],LD[0])[te]
rep('SITE NOW',cur);rep('SITE NOW, same prior scale',q)
R={}
for n,a in(('final',{}),('final, no shot locations',dict(noxg=True))):
    N,F,Q,P=anchored(W,sc,**a);score(n,N,F,Q);R[n]=(N,F,Q)
N,F,Q=R['final'];M=mi[te].astype(int);u=np.unique(M,return_inverse=True)[1];rng=np.random.default_rng(1)
for nm,a,b,o in(('next',N1,N,nxo[te]),('final',F1,F,res[te])):
    d=np.bincount(u,ll(a,o)-ll(b,o));bs=[d[rng.integers(0,len(d),len(d))].mean()/12 for _ in range(2000)];print(nm,'gain',d.mean()/12,'95%',np.percentile(bs,[2.5,97.5]).round(5))
print('calibration (said->happened)')
for nm,p,y in(('next goal',N.ravel(),np.eye(3)[nxo[te]].ravel()),('result',F.ravel(),np.eye(3)[res[te]].ravel()),('team scores',Q.ravel(),(np.c_[C[0]['y']>0,C[1]['y']>0][te]).ravel())):
    print(nm,' '.join(f'{p[m].mean()*100:.0f}->{y[m].mean()*100:.0f}' for lo in np.arange(0,1,.1) for m in [(p>=lo)&(p<lo+.1)] if m.sum()>50))
hh,tt=h[te],t[te]
for nm,a in(('old',(N0,F0)),('new',(N,F))):print(nm,' '.join(f"{int(b)}:{(a[0].argmax(1)==nxo[te])[m].mean()*100:.0f}/{(a[1].argmax(1)==res[te])[m].mean()*100:.0f}" for a_,b in sorted({(x,y) for x,y in zip(hh,tt)}) for m in [(hh==a_)&(tt==b)]))
# high-confidence calls
for th in(.8,.9):
    m=F.max(1)>=th;print('result >=',th,m.sum(),(F.argmax(1)==res[te])[m].mean().round(3))
S2=segs(G[cut:]);A2=feat(*[S2[:,j] for j in range(12)]);WF,seF=fitw(np.r_[A,A2],np.r_[S[:,12],S2[:,12]],np.r_[S[:,13],S2[:,13]],core)
json.dump(dict(w={n:round(float(WF[1+NM.index(n)]),3) for n in core},K1=K1,c1=[round(float(x),4) for x in c1],K2=K2,c2=[round(float(x),4) for x in c2],s1=round(float(s1),4)),open('hz.json','w'));print(open('hz.json').read())
WF[0]=0;N,F,Q,P=anchored(WF,sc);idx=np.where(te)[0];pick=np.random.default_rng(3).choice(len(idx),400,replace=False);out=[]
for j in pick:
    i=idx[j];first=h[i]==1 and t[i]<15;out.append(dict(h=0 if t[i]==0 else 1 if h[i]==1 else 2 if t[i]==45 else 3,m=float(t[i]),PR=[float(orig[k][i]*sc) for k in(0,1)],g=[int(C[k]['g'][i]) for k in(0,1)],r=[int(C[k]['red'][i]) for k in(0,1)],x=None if t[i]==0 else [[int(C[k]['n'][i]),None if first else int(C[k]['nr'][i]),float(C[k]['xg'][i])] for k in(0,1)],N=N[j].tolist(),F=F[j].tolist(),Q=Q[j].tolist()))
json.dump(out,open('parity.json','w'))
