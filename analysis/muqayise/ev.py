import pickle,numpy as np,math
from model import probs,K,LF
R=pickle.load(open('rows.pkl','rb'));R=[r for r in R if r[9]];n=len(R)
hs=np.array([r[4] for r in R]);as_=np.array([r[5] for r in R]);y=np.where(hs>as_,0,np.where(hs==as_,1,2));lg=np.array([r[1] for r in R]);d=np.array([r[0] for r in R])
def M(l):
    l=np.clip(np.array(l),.1,5.5);x=np.exp(K*np.log(l[:,:1])-l[:,:1]-LF);z=np.exp(K*np.log(l[:,1:])-l[:,1:]-LF);m=x[:,:,None]*z[:,None,:];a,b=l[:,0],l[:,1];r=-.06
    m[:,0,0]*=1-a*b*r;m[:,0,1]*=1+a*r;m[:,1,0]*=1+b*r;m[:,1,1]*=1-r;return m/m.sum((1,2),keepdims=True)
I,J=np.indices((11,11));W=lambda m:np.stack([m[:,I>J].sum(1),m[:,I==J].sum(1),m[:,I<J].sum(1)],1)
od=1/np.array([r[9] for r in R]);bk=od/od.sum(1,keepdims=True)
def blend(l,w=.75):
    l=np.clip(np.array(l),.1,5.5);s=l.sum(1);P=W(M(l));g=(1-w)*(P[:,0]-P[:,2])+w*(bk[:,0]-bk[:,2]);z0=np.log(l[:,0]/l[:,1]);lo=np.full(n,-2.);hi=np.full(n,2.)
    for _ in range(18):
        z=(lo+hi)/2;a=s/(1+np.exp(-z0-2*z));p=W(M(np.c_[a,s-a]));k=p[:,0]-p[:,2]<g;lo=np.where(k,z,lo);hi=np.where(k,hi,z)
    return np.c_[a,s-a]
LV=np.array([r[6] for r in R]);LA=np.array([r[7] for r in R]);LN=np.array([r[8] for r in R]);LM=np.exp((np.log(LV)+np.log(LN))/2);LQ=np.exp((np.log(LA)+np.log(LN))/2)
X={'SITE own':LV,'SITE own(all)':LA,'NEW own':LN,'SITE+NEW own':LM,'SITE live (+odds)':blend(LV),'NEW+odds':blend(LN),'SITE+NEW+odds':blend(LM),'ALL+NEW own':LQ,'ALL+odds':blend(LA),'ALL+NEW+odds':blend(LQ)}
MM={k:M(v) for k,v in X.items()};PP={k:W(m) for k,m in MM.items()};PP['BOOKMAKER']=bk
LL={k:-np.log(p[np.arange(n),y]) for k,p in PP.items()};AC={k:p.argmax(1)==y for k,p in PP.items()}
print('matches',n,'home/draw/away',np.bincount(y)/n)
for k,p in PP.items():
    mx=p.max(1);h=AC[k];o=f'{k:18} acc {h.mean():.4f} ll {LL[k].mean():.4f} says {mx.mean():.3f}'
    for lo,hi in((.33,.45),(.45,.55),(.55,.65),(.65,.75),(.75,1)):
        q=(mx>=lo)&(mx<hi);o+=f' | {lo:.2f}+ {q.sum()} {mx[q].mean():.3f}>{h[q].mean():.3f}'
    print(o)
rg=np.random.default_rng(1);wk=d//7;uw=np.unique(wk);G=[np.where(wk==u)[0] for u in uw]
def boot(a,b):
    z=[]
    for _ in range(2000):
        s=rg.integers(0,len(G),len(G));i=np.concatenate([G[k] for k in s]);z.append((a[i]-b[i]).mean())
    return np.percentile(z,[2.5,97.5]).round(4)
for a,b in(('NEW own','SITE own'),('SITE own(all)','SITE own'),('NEW own','SITE own(all)'),('ALL+NEW own','SITE own(all)'),('ALL+NEW own','SITE own'),('ALL+odds','SITE live (+odds)'),('ALL+NEW+odds','SITE live (+odds)'),('ALL+NEW+odds','BOOKMAKER'),('SITE+NEW own','NEW own'),('SITE+NEW own','SITE own'),('NEW own','BOOKMAKER'),('SITE live (+odds)','NEW own'),('SITE live (+odds)','BOOKMAKER'),('NEW+odds','SITE live (+odds)'),('SITE+NEW+odds','SITE live (+odds)')):
    print(f'{a} - {b}: ll {(LL[a]-LL[b]).mean():+.4f} {boot(LL[a],LL[b])} acc {(AC[a]*1.-AC[b]).mean():+.4f} {boot(AC[a]*1.,AC[b]*1.)}')
s,w=PP['SITE own'].argmax(1),PP['NEW own'].argmax(1);q=s!=w;print('disagree',q.sum(),'site right',(s==y)[q].sum(),'new right',(w==y)[q].sum(),'| agree',(~q).sum(),(s==y)[~q].mean())
L=['SITE own(all)','SITE own','NEW own','SITE live (+odds)','BOOKMAKER']
def seg(nm,q):print(f'{nm:26}{q.sum():5}',' '.join(f'{k[:14]} {AC[k][q].mean():.3f}/{LL[k][q].mean():.3f}' for k in L))
big=np.isin(lg,['E0','SP1','I1','D1','F1']);seg('top5',big);seg('E1-EC',np.isin(lg,['E1','E2','E3','EC']));seg('Scot lower',np.isin(lg,['SC1','SC2','SC3']));seg('2nd div D2 I2 SP2 F2',np.isin(lg,['D2','I2','SP2','F2']));seg('N1 B1 P1 T1 G1 SC0',np.isin(lg,['N1','B1','P1','T1','G1','SC0']));seg('other countries',np.isin(lg,'ARG AUT BRA CHN DEN FIN IRL JAP MEX NOR POL ROM SWE SUI USA'.split()))
fav=bk.max(1);seg('clear fav bk>=.6',fav>=.6);seg('even bk<.42',fav<.42);seg('home won',y==0);seg('draw',y==1);seg('away won',y==2);seg('Sep-Oct',d<np.median(d));seg('Nov-Dec',d>=np.median(d))
print('markets: mean said, real, logloss, acc')
for nm,f in(('over2.5',lambda i,j:i+j>2),('btts',lambda i,j:(i>0)&(j>0)),('1X',lambda i,j:i>=j),('X2',lambda i,j:i<=j),('home scores',lambda i,j:i>0),('away scores',lambda i,j:j>0),('home<3',lambda i,j:i<3),('away<3',lambda i,j:j<3)):
    t=f(hs,as_)
    for k in('SITE own','NEW own','SITE live (+odds)'):
        p=MM[k][:,f(I,J)].sum(1);h=p>=.9;h8=(p>=.8)&(p<.9);print(f'{nm:12}{k:18}{p.mean():.3f} {t.mean():.3f} ll {-np.log(np.where(t,p,1-p)).mean():.4f} acc {((p>.5)==t).mean():.3f} 90+: {h.sum()} {t[h].mean() if h.any() else 0:.3f} 80-90: {h8.sum()} {t[h8].mean() if h8.any() else 0:.3f}')

hf=d<np.median(d)
for k in('SITE own','SITE own(all)','NEW own','ALL+NEW own','SITE live (+odds)','ALL+NEW+odds','BOOKMAKER'):print(k,'half1 %.4f %.4f half2 %.4f %.4f'%(AC[k][hf].mean(),LL[k][hf].mean(),AC[k][~hf].mean(),LL[k][~hf].mean()),'right',AC[k].sum())
