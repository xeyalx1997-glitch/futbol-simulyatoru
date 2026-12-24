import json,numpy as np
A=np.array(json.load(open('sig.out.json')),float);g,h,m,i,p,p0,y,P,Y,d,f,pp,pf,rc=A.T
print('all',len(A),'said',p.mean().round(3),'came',y.mean().round(3))
def s(n,q):
    if q.sum()>30:
        G=len(np.unique(g[q]));print(f'{n:44} n {q.sum():6} games {G:5} said {p[q].mean()*100:.0f} came {y[q].mean()*100:.1f} +-{196*(y[q].mean()*(1-y[q].mean())/q.sum())**.5:.1f} | without shots {p0[q].mean()*100:.0f} | to end said {P[q].mean()*100:.0f} came {Y[q].mean()*100:.0f}')
for a in np.arange(0,.7,.05):s(f'next 15: {a:.2f}-{a+.05:.2f}',(p>=a)&(p<a+.05))
q=m<80
for t in(.3,.35,.4,.45,.5):s(f'<80min p>={t}',q&(p>=t))
print('--- pressure factor');
for a,b in((.0,.85),(.85,.95),(.95,1.05),(1.05,1.15),(1.15,1.25),(1.25,3)):s(f'factor {a}-{b}',q&(f>=a)&(f<b))
print('--- rose vs 10 min ago');r=p-pp
for a,b in((-1,-.05),(-.05,-.02),(-.02,.02),(.02,.05),(.05,.08),(.08,1)):s(f'change {a}..{b}',q&(pp>=0)&(r>=a)&(r<b))
print('--- pressure rise, no goal effect');r=f/np.where(pf>0,pf,1)
for a,b in((0,.92),(.92,1),(1,1.05),(1.05,1.1),(1.1,2)):s(f'factor ratio {a}..{b}',q&(pf>0)&(r>=a)&(r<b))
print('--- losing by one');
for a,b in((58,70),(70,79),(80,90)):s(f'-1, minute {a}-{b}',(d==-1)&(m>=a)&(m<b))
for lo,hi in((0,1),(1,1.1),(1.1,3)):s(f'-1, minute 68-90, factor {lo}-{hi}',(d==-1)&(m>=68)&(f>=lo)&(f<hi))
print('--- recent shots');
for a,b in((0,1),(1,2),(2,3),(3,4),(4,5),(5,6),(6,30)):s(f'shots last15 {a}..{b-1}',q&(rc>=a)&(rc<b))
for a,b in((0,1),(1,3),(3,5),(5,30)):s(f'shots last15 {a}..{b-1}, own p0 .15-.25',q&(rc>=a)&(rc<b)&(p0>.15)&(p0<.25))
print('share of games with a >=.35 / .4 signal',[len(np.unique(g[q&(p>=t)]))/len(np.unique(g)) for t in(.3,.35,.4)])
def auc(s,y):
    o=np.argsort(s);R=np.empty(len(s));R[o]=np.arange(len(s));n=y.sum();return(R[y==1].sum()-n*(n-1)/2)/n/(len(y)-n)
print('AUC with shots',auc(p[q],y[q]),'without',auc(p0[q],y[q]))
