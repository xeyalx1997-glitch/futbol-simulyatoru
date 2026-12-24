exec(open('rule.py').read().split("def first(k):")[0].rsplit("ord_=",1)[0])
from collections import Counter
print('grid',sorted(set(m))[:12],len(m),Counter(o[0] for d_ in D[:300] for o in d_['o']).most_common(12))
W=(3,5,10,15);N_=len(g);S={(w,k):np.zeros(N_) for w in W for k in('n','x','c')};B={(w,k):np.zeros(N_) for w in W for k in('n','x','c')}
by={};
for r in range(N_):by.setdefault(g[r],[]).append(r)
for q,rows in by.items():
    d_=D[q];sh=[np.array([[e[1]>1,e[2],e[3]] for e in d_['x'] if e[0]==t] or np.zeros((0,3)),float).reshape(-1,3) for t in(0,1)]
    co=[np.array([[e[2]>1,e[3],1] for e in d_['o'] if e[0].startswith('corner') and e[1]==t] or np.zeros((0,3)),float).reshape(-1,3) for t in(0,1)]
    for r in rows:
        H=h[r]>2;M=m[r]
        for t,T in((int(i[r]),S),(1-int(i[r]),B)):
            for L,ks in((sh[t],('n','x')),(co[t],('c',))):
                if not len(L):continue
                bef=(L[:,0]==H)&(L[:,1]<=M)
                for w in W:
                    z=L[bef&(L[:,1]>M-w)]
                    T[w,ks[0]][r]=len(z)
                    if len(ks)>1:T[w,'x'][r]=z[:,2].sum()
np.savez('t5.npz',**{f'S{w}{k}':v for (w,k),v in S.items()},**{f'B{w}{k}':v for (w,k),v in B.items()})
# only minutes where the last 15 minutes are inside the same half
ok=((h<2)&(m>=15)&(m<=45)|(h>2)&(m>=60)&(m<=80));print('rows',ok.sum(),'new',(ok&te).sum())
def tab(n,k):
    a_=[]
    for T in(~te,te):
        z=k&ok&T;a_.append(f'n {z.sum():6} model {p[z].mean()*100:.1f} came {y[z].mean()*100:.1f}±{196*(y[z].mean()*(1-y[z].mean())/z.sum())**.5:.1f}')
    print(f'{n:44} old {a_[0]} | NEW {a_[1]}')
s5,s10,s15=S[5,'n'],S[10,'n'],S[15,'n'];x5,x10,x15_=S[5,'x'],S[10,'x'],S[15,'x']
print('--- own shots');[tab(f'shots last5 = {k}'+('+' if k==3 else ''),(s5==k) if k<3 else s5>=3) for k in range(4)]
tab('tempo up: last5>=2, 10 before that 0',(s5>=2)&(s15-s5==0));tab('tempo down: last5=0, 10 before >=3',(s5==0)&(s15-s5>=3))
tab('danger up: xg5>=.25, before<.1',(x5>=.25)&(x15_-x5<.1));tab('danger down: xg5=0, before>=.35',(x5==0)&(x15_-x5>=.35))
tt=s5+B[5,'n'];pr=s15+B[15,'n']-tt;tab('match tempo up: 4+ shots last5, <=2 before',(tt>=4)&(pr<=2));tab('match tempo down: 0 last5, 5+ before',(tt==0)&(pr>=5))
tab('10min: 4+ shots last10',s10>=4);tab('10min: 0 shots last10',s10==0);tab('corners last5>=2',S[5,'c']>=2)
def fit(F,Y_,off,tr,ev,l=5.):
    X_=np.column_stack([np.ones(N_)]+F);mu=X_[tr].mean(0);sd=X_[tr].std(0)+1e-9;mu[0]=0;sd[0]=1;X_=(X_-mu)/sd;w=np.zeros(X_.shape[1]);A1=X_[tr];t=Y_[tr];o=off[tr]
    for _ in range(8):
        u=1/(1+np.exp(-(A1@w+o)));w+=np.linalg.solve(A1.T@(A1*(u*(1-u))[:,None])+l*np.eye(len(w)),A1.T@(t-u)-l*w)
    return 1/(1+np.exp(-(X_@w+off))),w
off=np.log(p/(1-p));ll=lambda u,z:-(y[z]*np.log(u[z])+(1-y[z])*np.log(1-u[z]))
def auc(u,z):
    r=np.argsort(np.argsort(u[z]))+1;t=y[z]==1;return (r[t].sum()-t.sum()*(t.sum()+1)/2)/(t.sum()*(~t).sum())
tr,ev=ok&~te,ok&te;b0,_=fit([],y,off,tr,ev);L0=ll(b0,ev);print('--- model + extra, tested on NEW: base logloss %.5f auc %.4f'%(L0.mean(),auc(b0,ev)));gs=g[ev];ug,ix=np.unique(gs,return_inverse=True)
sets={'last5 shots,xg (both)':[S[5,'n'],S[5,'x'],B[5,'n'],B[5,'x']],'last10 shots,xg (both)':[S[10,'n'],S[10,'x'],B[10,'n'],B[10,'x']],'last3+5+10 all':[Q[w,k] for w in(3,5,10) for k in('n','x','c') for Q in(S,B)],'change 5 vs 10 before':[s5/5-(s15-s5)/10,x5/5-(x15_-x5)/10,tt/5-pr/10],'corners last5,10':[S[5,'c'],S[10,'c'],B[5,'c'],B[10,'c']]}
U={}
for n,F in sets.items():
    u,w=fit(F,y,off,tr,ev);U[n]=u;d_=L0-ll(u,ev);c_=np.bincount(ix,d_);se=c_.std()*len(c_)**.5/len(d_);print(f'{n:26} gain x1e5 {d_.mean()*1e5:6.1f} ±{196e5*se/100*1:.1f} auc {auc(u,ev):.4f} mean change of p {np.abs(u-b0)[ev].mean()*100:.2f} pts, max {np.abs(u-b0)[ev].max()*100:.1f}',np.round(w[1:],3)[:6])
