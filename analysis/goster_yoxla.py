# Do the indicators in goster.py improve the site's 15-minute goal chance on unseen matches? Result: no (gain 0.00017, 95% -0.00023..+0.00060)
import numpy as np,json
from sklearn.ensemble import HistGradientBoostingClassifier as H
z=np.load('feat.npz');A,X,te=z['A'],z['X'].astype(float),z['te'];NM=json.load(open('feat.json'));tr=~te
p=np.clip(A[:,4],.002,.98);y=A[:,6];off=np.log(p/(1-p));g=A[:,-1].astype(int)
mu,sd=X[tr].mean(0),X[tr].std(0)+1e-9;Z=(X-mu)/sd
ll=lambda q:-np.where(y[te]==1,np.log(q),np.log(1-q))
def auc(s,y):
    o=np.argsort(s);R=np.empty(len(s));R[o]=np.arange(len(s));n=y.sum();return(R[y==1].sum()-n*(n-1)/2)/n/(len(y)-n)
def fit(c,l=200,sl=True):
    B=np.c_[np.ones(len(Z)),off,Z[:,c]];w=np.zeros(B.shape[1]);R=np.eye(len(w))*l;R[0,0]=0
    for _ in range(8):
        q=1/(1+np.exp(-(off[tr]+B[tr]@w)));W=q*(1-q);Hs=(B[tr]*W[:,None]).T@B[tr]+R;w+=np.linalg.solve(Hs,B[tr].T@(y[tr]-q)-R@w)
    q=1/(1+np.exp(-(off[te]+B[te]@w)));return q,w,np.sqrt(np.diag(np.linalg.inv(Hs)))
u,inv=np.unique(g[te],return_inverse=True);rng=np.random.default_rng(0);IX=rng.integers(0,len(u),(1000,len(u)))
b0=ll(p[te])
def rep(nm,q):
    d=b0-ll(q);s=np.bincount(inv,d);c=np.bincount(inv);bs=s[IX].sum(1)/c[IX].sum(1);h=q>=.3;print(f'{nm:34} logloss {ll(q).mean():.5f} gain {d.mean():+.5f} [{np.percentile(bs,2.5):+.5f},{np.percentile(bs,97.5):+.5f}] AUC {auc(q,y[te]):.4f} | >=30%: n {h.sum()} came {y[te][h].mean():.3f} | >=40%: n {(q>=.4).sum()} came {y[te][q>=.4].mean():.3f}',flush=True)
rep('site now',p[te])
G={'subs':['subs'],'tempo':['tempo'],'team scoring minutes':['habit'],'form':['form'],'corners':['corners'],'fouls/cards/offside':['fouls','yellow','offside'],'shots on target/xG':['sot','xg1','shots5','xg luck'],'recent goal/VAR/woodwork':['goal in','own goal','opp goal','wood','VAR'],'minute x score':['minute','late','home','2nd','fav']}
for n,k in G.items():
    c=[i for i,s in enumerate(NM) if any(s.startswith(a) or a in s for a in k)];rep('+ '+n,fit(c)[0])
q,w,se=fit(list(range(len(NM))));rep('+ all 42, linear',q)
o=np.argsort(-abs(w[2:]/se[2:]));print('strongest',[(NM[i],round(w[2+i],3),round(w[2+i]/se[2+i],1)) for i in o[:14]])
m=H(max_iter=250,learning_rate=.03,max_leaf_nodes=12,min_samples_leaf=800,l2_regularization=50,random_state=0,early_stopping=False);F=np.c_[off,X];m.fit(F[tr],y[tr]);rep('+ all 42, tree model',np.clip(m.predict_proba(F[te])[:,1],.002,.98))
np.save('qlin.npy',q)
