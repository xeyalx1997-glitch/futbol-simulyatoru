# Are over/under and both-score chances right? own model, with odds for the 2.5 line where known; plus the live model
import sys,csv,datetime as dt,numpy as np
sys.path.insert(0,'pipeline');import model as Mo
R=Mo.load();out=Mo.run(R)[0];K={(r[0].isoformat(),r[1],r[2],r[3]):i for i,r in enumerate(R)};U={}
def f(x):
    try:v=float(x);return v if v>1 else 0
    except:return 0
for x in csv.DictReader(open('data/matches.csv')):
    i=K.get((x['MatchDate'],x['Division'],x['HomeTeam'].strip(),x['AwayTeam'].strip()));a,b=f(x.get('Over25')),f(x.get('Under25'))
    if i is not None and a and b and x['MatchDate']>'2021-07' and out[i][2]>=8:U[i]=(a,b)
def M(L):
    k=np.arange(11);x=np.exp(k*np.log(L[:,:1])-L[:,:1]-Mo.LF);y=np.exp(k*np.log(L[:,1:])-L[:,1:]-Mo.LF);m=x[:,:,None]*y[:,None,:];a,b=L.T;r=-.06;m[:,0,0]*=1-a*b*r;m[:,0,1]*=1+a*r;m[:,1,0]*=1+b*r;m[:,1,1]*=1-r;return m/m.sum((1,2),keepdims=True)
I,J=np.indices((11,11))
def rep(nm,L,G):
    m=M(L);t=G.sum(1);print('==',nm,len(L))
    for n,q,h in [(f'over {z}',m[:,I+J>z].sum(1),t>z) for z in(.5,1.5,2.5,3.5,4.5,5.5)]+[('both score',m[:,(I>0)&(J>0)].sum(1),(G>0).all(1)),('home over 1.5',m[:,I>1].sum(1),G[:,0]>1)]:
        e=np.quantile(q,[0,.1,.5,.9,1]);print(f'  {n:14} said {q.mean()*100:.1f} came {h.mean()*100:.1f} | '+' '.join(f'{q[z].mean()*100:.0f}->{h[z].mean()*100:.0f}' for a,b in zip(e[:-1],e[1:]) for z in[(q>=a)&(q<=b)]))
al=[i for i in range(len(R)) if R[i][0].year>=2023 and out[i][2]>=8];rep('own model, all leagues since 2023',np.array([out[i][:2] for i in al]),np.array([R[i][4:6] for i in al]))
I2=np.array(sorted(U));q=1/np.array([U[i] for i in I2]);lo=np.full(len(q),.7);hi=np.full(len(q),1.6)
for _ in range(30):k=(lo+hi)/2;s=(q**k[:,None]).sum(1);lo=np.where(s>1,k,lo);hi=np.where(s>1,hi,k)
L=np.array([out[i][:2] for i in I2]);tg=.95*q[:,0]**k+.05*M(L)[:,I+J>2].sum(1);a=np.full(len(L),.2);b=np.full(len(L),4.)
for _ in range(24):z=(a+b)/2;v=M(L*z[:,None])[:,I+J>2].sum(1);a=np.where(v<tg,z,a);b=np.where(v<tg,b,z)
rep('with the 2.5 odds, as the site does',L*a[:,None],np.array([R[i][4:6] for i in I2]))
