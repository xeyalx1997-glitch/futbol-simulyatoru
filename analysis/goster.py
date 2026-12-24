# 42 extra in-play indicators, built from all.json (siqnal.py export with every event) and all.out.json (siqnal.mjs run on it)
import json,numpy as np,bisect,collections
D=json.load(open('all.json'));A=np.array(json.load(open('all.out.json')),float)
o=np.lexsort((A[:,3],A[:,2],A[:,1],A[:,-1]));A=A[o]
key=lambda hh,t:(hh-1)*1000+t
BK=[0,15,30,46,60,75,200]
def bucket(hh,t):return min(2,int(t//15)) if hh==1 else 3 if t<60 else 4 if t<75 else 5
base=np.array([.13,.145,.17,.16,.165,.23])
S=collections.defaultdict(lambda:[np.zeros(6),np.zeros(6),[],[]])   # scored / conceded by period, recent goals-minus-expected
pre=[]
for d in D:      # chronological: only earlier matches feed each profile
    row=[]
    for i in(0,1):
        s=S[d['l'],d['n'][i]];k=25
        row.append([(s[0]+k*base)/(s[0].sum()+k)/base,(s[1]+k*base)/(s[1].sum()+k)/base,sum(s[2][-6:])/8,sum(s[3][-6:])/8,len(s[2])])
    pre.append(row)
    for i in(0,1):
        s=S[d['l'],d['n'][i]]
        for g in d['g']:s[0 if g[0]==i else 1][bucket(g[1],g[2])]+=1
        s[2].append(d['s'][i]-d['L'][i]);s[3].append(d['s'][1-i]-d['L'][1-i])
NM=['minute shots5','sot15','xg15','shots5 opp','sot15 opp','xg15 opp','corners15','corners15 opp','corners all','corners all opp','fouls15','fouls15 opp','offside15','yellow','yellow opp','subs15','subs15 opp','subs all','subs all opp','tempo15','tempo all','goal in last 5','own goal last 10','opp goal last 10','wood/pen miss 15','VAR 15','period scored habit','period conceded habit opp','form attack','form attack opp','form defence','form defence opp','home','2nd half','minute','late','trail late','lead late','draw late','fav','xg luck','xg luck opp']
def T(ev,i,hh,m,lo):return sum(1 for e in ev if e[0]==i and e[1]==hh and lo<e[2]<=m)
X=np.zeros((len(A),len(NM)),np.float32)
cur=-1
for r in range(len(A)):
    n=int(A[r,-1]);hh=1 if A[r,1]<2 else 2;m=A[r,2];i=int(A[r,3]);j=1-i;d=D[n]
    if n!=cur:
        cur=n;O=collections.defaultdict(list)
        for e in d['o']:O[e[0]].append(e[1:])
        c,fo,of,ye,su,va=(O[k] for k in('corner-award','foul','offside','yellow-card','substitution','var---refere'))
        so=[e for e in d['x'] if e[4]]
    all_=lambda ev,q:sum(1 for e in ev if e[0]==q and(e[1]<hh or e[1]==hh and e[2]<=m))
    l=m-15;sh=d['x'];w=lambda ev,q,lo=l:T(ev,q,hh,m,lo)
    xg=lambda q,lo:sum(e[3] for e in sh if e[0]==q and e[1]==hh and lo<e[2]<=m);xa=lambda q:sum(e[3] for e in sh if e[0]==q and(e[1]<hh or e[1]==hh and e[2]<=m))
    ga=lambda q:all_(d['g'],q);dd=A[r,9];la=hh==2 and m>=68;L=d['L'];b=bucket(hh,m+5) if not(hh==1 and m+5>=46) else 2;p=pre[n]
    X[r]=[w(sh,i,m-5),w(so,i),xg(i,l),w(sh,j,m-5),w(so,j),xg(j,l),w(c,i),w(c,j),all_(c,i),all_(c,j),w(fo,i),w(fo,j),w(of,i),all_(ye,i),all_(ye,j),w(su,i),w(su,j),all_(su,i),all_(su,j),w(sh,i)+w(sh,j),(all_(sh,i)+all_(sh,j))/max(10,m),w(d['g'],i,m-5)+w(d['g'],j,m-5),w(d['g'],i,m-10),w(d['g'],j,m-10),sum(1 for e in sh if e[0]==i and e[1]==hh and l<e[2]<=m and e[3]>.7),w(va,i)+w(va,j),np.log(p[i][0][b]),np.log(p[j][1][b]),p[i][2],p[j][2],p[i][3],p[j][3],i==0,hh==2,m/90,la,la*(dd<0),la*(dd>0),la*(dd==0),np.log(L[i]/L[j]),ga(i)-xa(i),ga(j)-xa(j)]
te=np.array([D[int(k)]['d']>='2026-07-15' for k in A[:,-1]]);np.savez('feat.npz',A=A,X=X,te=te);json.dump(NM,open('feat.json','w'));print(X.shape,te.sum(),np.isnan(X).sum(),'matches with habit data',np.mean([min(p[0][4],p[1][4])>=10 for p in pre]))
