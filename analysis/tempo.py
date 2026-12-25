import json,glob,math,re,numpy as np,sys
SH=.44;SC=[[.601,.575],[.594,.59],[.545,.536],[.544,.558],[.57,.612]]
dec=lambda m:(1+m/100 if m>0 else 1+100/-m)
def P(l,n=9):return np.array([math.exp(-l)*l**k/math.factorial(k) for k in range(n)])
gx=[(t,s) for t in np.arange(1.6,4.41,.1) for s in np.arange(-2.6,2.61,.1) if t-abs(s)>.35]
tab=[]
for t,s in gx:
    h,a=(t+s)/2,(t-s)/2;M=np.outer(P(h),P(a));I=np.add.outer(np.arange(9),np.arange(9))
    tab.append([np.tril(M,-1).sum(),np.trace(M),np.triu(M,1).sum()]+[M[I>L].sum() for L in(1.5,2.5,3.5,4.5)])
tab=np.array(tab)
def lam(ko):
    if any(x is None for x in ko[:3]) or 0 in ko[:3]:return
    q=np.array([1/dec(x) for x in ko[:3]]);q/=q.sum();e=((tab[:,:3]-q)**2).sum(1)
    if ko[3] in(1.5,2.5,3.5,4.5) and ko[4] and ko[5]:
        a,b=1/dec(ko[4]),1/dec(ko[5]);e=e+(tab[:,3+int(ko[3]-1.5)]-a/(a+b))**2
    t,s=gx[int(e.argmin())];return (t+s)/2,(t-s)/2
def mm(s,p):
    m=re.match(r"(\d+)'(?:\+(\d+))?",s or '');
    if not m:return None
    return max(0,int(m[1])-.5+int(m[2] or 0))
left=lambda u:.88*(1-u)+.12*(1-u*u)
def frac(h,m):
    u=min(.98,m/47) if h==1 else min(.98,max(0,(m-45)/50));one=left(u) if h==1 else 0;two=left(u) if h==2 else 1;return one,two
R=[];nm=0;nog=0;seen=0
for f in glob.glob('hist/*.json'):
    d=json.load(open(f));seen+=1
    ev=[(k,i,p,mm(c,p)) for k,i,p,c in d['ev']];ev=[e for e in ev if e[3] is not None and e[2] in(1,2)]
    sh=[e for e in ev if e[0].startswith(('shot','goal','penalty---scored')) ]
    if len(sh)<8 or len({e[2] for e in sh})<2:continue
    go=[e for e in ev if e[0].startswith('goal') or e[0]=='penalty---scored' or e[0]=='own-goal'];s=[int(x or 0) for x in d['s']]
    cnt=[sum(e[1]==i for e in go) for i in(0,1)]
    if cnt!=s:nog+=1;continue
    L=lam(d['ko'])
    if not L:continue
    nm+=1
    for h,t in((1,20),(1,32),(2,46),(2,58),(2,68),(2,78)):
        bef=lambda e:e[2]<h or(e[2]==h and e[3]<=t)
        rec=lambda e:bef(e) and (e[2]==h and e[3]>t-15 or (h==2 and t<60 and e[2]==1 and e[3]>45-(60-t)))
        g=[sum(bef(e) and e[1]==i for e in go) for i in(0,1)];one,two=frac(h,t);done=1-SH*one-(1-SH)*two;row=[]
        for i in(0,1):
            z=SC[max(-2,min(2,g[i]-g[1-i]))+2][i];base=L[i]*(SH*one*z/SC[2][i]+z*two)
            S=sum(bef(e) and e[1]==i for e in sh);T=sum(bef(e) and e[1]==i and (e[0]=='shot-on-target' or e in go) for e in sh)
            r=sum(rec(e) and e[1]==i for e in sh);co=sum(bef(e) and e[1]==i and e[0]=='corner-awarded' for e in ev);rc=sum(rec(e) and e[1]==i and e[0]=='corner-awarded' for e in ev)
            red=sum(bef(e) and e[1]==i and e[0]=='red-card' for e in ev);fo=sum(rec(e) and e[1]==i and e[0]=='foul' for e in ev)/2;su=sum(bef(e) and e[1]==i and e[0]=='substitution' for e in ev)
            row.append(dict(b=base,S=S,T=T,r=r,co=co,rc=rc,red=red,fo=fo,su=su,L=L[i],done=done,y=s[i]-g[i],g=g[i]))
        R.append((d['date'],h,t,row))
print('files',seen,'used',nm,'goal mismatch',nog)
R.sort(key=lambda x:x[0]);json.dump(R,open('tempo.json','w'))
