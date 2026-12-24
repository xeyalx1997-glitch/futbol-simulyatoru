# Results only, no odds. Goals ~ Poisson: mu + home + attack(team) - defence(opponent); a team's level is shrunk to its league's level,
# league levels are linked by cup and cross-league games. Newer games weigh more. Dixon-Coles correction for low scores.
import json,glob,numpy as np,datetime as dt,sys
from scipy.optimize import minimize
from scipy.sparse import csr_matrix
from collections import Counter,defaultdict
from math import lgamma
def load(perf=True):
    import re
    G={};key=lambda n:re.sub(r'\s*(\d\d/\d\d|20\d\d)\s*$','',n or '?')
    sc=lambda t:(lambda s:s.get('REGULAR',s.get('FINAL_SCORE',s.get('CURRENT'))))(t.get('scores') or {})
    for f in glob.glob('old/*.json'):
        try:d=json.load(open(f))['data']['data']
        except Exception:continue
        for m in d:
            h,a=m['homeTeam'],m['awayTeam'];x,y=sc(h),sc(a)
            if x is None or y is None or m['status'] not in('ENDED','FINISHED_AFTER_PENALTIES','FINISHED_AFTER_EXTRA_TIME') or m['status']!='ENDED' and 'REGULAR' not in h['scores']:continue
            k=key((m.get('season') or {}).get('name'));G[m['id']]=(m['date']/864e5,h['id'],a['id'],x,y,k,k,(m.get('country') or {}).get('id',''),h.get('teamName',''),a.get('teamName',''),k)
    if perf:
        for f in glob.glob('perf/*.json'):
            d=json.load(open(f)).get('data') or {}
            for l in d.values():
                for m in l or []:
                    x,y=(m['ht'].get('s') or {}).get('r'),(m['at'].get('s') or {}).get('r')
                    if x is None or y is None or m['s']!='ENDED' or m['i'] in G:continue
                    k=key(m['se']['n']);G[m['i']]=(m['d']/864e5,m['ht']['i'],m['at']['i'],x,y,k,k,'',m['ht']['n'],m['at']['n'],k)
    return sorted(G.values())
def fit(G,now,half=150,rt=6.,rl=1.5):
    G=[g for g in G if g[0]<now]
    lg=defaultdict(Counter)
    for g in G:lg[g[1]][g[5]]+=1;lg[g[2]][g[5]]+=1
    T={t:i for i,t in enumerate(lg)};home={t:c.most_common(1)[0][0] for t,c in lg.items()};L={l:i for i,l in enumerate(sorted(set(home.values())))}
    C={l:i for i,l in enumerate(sorted({g[5] for g in G}))}
    nT,nL,nC=len(T),len(L),len(C);tl=np.array([L[home[t]] for t in T])
    h=np.array([T[g[1]] for g in G]);a=np.array([T[g[2]] for g in G]);c=np.array([C[g[5]] for g in G]);x=np.array([g[3] for g in G],float);y=np.array([g[4] for g in G],float);x=np.minimum(x,6);y=np.minimum(y,6)
    w=.5**((now-np.array([g[0] for g in G]))/half)
    # params: mu,home, atk[nT],dfn[nT], league strength s[nL], goals level per competition k[nC], home adv per competition v[nC]
    I=np.cumsum([2,nT,nT,nL,nC,nC])
    def un(p):return p[0],p[1],p[2:I[1]],p[I[1]:I[2]],p[I[2]:I[3]],p[I[3]:I[4]],p[I[4]:I[5]]
    def f(p):
        mu,ho,A,D,S,Kc,V=un(p);d=S[tl[h]]-S[tl[a]];hv=(ho+V[c])/2
        lx=np.clip(mu+Kc[c]+hv+A[h]-D[a]+d,-4,2.2);ly=np.clip(mu+Kc[c]-hv+A[a]-D[h]-d,-4,2.2);ex,ey=np.exp(lx),np.exp(ly)
        rx,ry=w*(ex-x),w*(ey-y);F=(w*(ex-x*lx+ey-y*ly)).sum()+rt/2*((A**2).sum()+(D**2).sum())+rl/2*(S**2).sum()+4*(Kc**2).sum()+15*(V**2).sum()
        g=np.zeros_like(p);g[0]=(rx+ry).sum();g[1]=(rx-ry).sum()/2;b=lambda i,v,n:np.bincount(i,v,n)
        g[2:I[1]]=b(h,rx,nT)+b(a,ry,nT)+rt*A;g[I[1]:I[2]]=-b(a,rx,nT)-b(h,ry,nT)+rt*D
        g[I[2]:I[3]]=b(tl[h],rx-ry,nL)-b(tl[a],rx-ry,nL)+rl*S;g[I[3]:I[4]]=b(c,rx+ry,nC)+8*Kc;g[I[4]:I[5]]=b(c,(rx-ry)/2,nC)+30*V
        return F,g
    p=np.zeros(I[5]);p[0]=.25;p[1]=.25;r=minimize(f,p,jac=True,method='L-BFGS-B',options={'maxiter':250})
    mu,ho,A,D,S,Kc,V=un(r.x);n=np.bincount(h,w,nT)+np.bincount(a,w,nT)
    def lam(H,Aw,comp):
        i,j=T[H],T[Aw];k=C.get(comp);kc=Kc[k] if k is not None else 0;v=(ho+(V[k] if k is not None else 0))/2;d=S[tl[i]]-S[tl[j]]
        return np.exp(mu+kc+v+A[i]-D[j]+d),np.exp(mu+kc-v+A[j]-D[i]-d)
    return dict(T=T,lam=lam,n=n,home=home)
LF=np.array([lgamma(i+1) for i in range(11)]);K=np.arange(11)
def mat(l,m,rho=-.06):
    P=np.outer(np.exp(-l+K*np.log(l)-LF),np.exp(-m+K*np.log(m)-LF));P[0,0]*=1-l*m*rho;P[0,1]*=1+l*rho;P[1,0]*=1+m*rho;P[1,1]*=1-rho;return P/P.sum()
def wdl(P):return np.tril(P,-1).sum(),np.trace(P),np.triu(P,1).sum()
