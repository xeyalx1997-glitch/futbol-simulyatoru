# Build rows: every match at many minutes, with the site's current live model and candidate features
import json,glob,math,re,numpy as np
src=open('src/tempo.py').read().split('R=[];')[0];exec(src)
from oddsjoin import find
am=lambda o:None if o is None else (o-1)*100 if o>=2 else -100/(o-1)
XG={}
def load():
    out=[]
    for f in glob.glob('h2/*.json'):
        try:d=json.load(open(f))
        except Exception:continue
        ev=[(e[0],e[1],e[2],mm(e[3],0),e[4] if len(e)>4 else '') for e in d['ev']];ev=[e for e in ev if e[3] is not None and e[2] in(1,2)]
        go=[e for e in ev if re.match('goal|penalty---scored|own-goal',e[0])];sh=[e for e in ev if e[0].startswith(('shot','goal','penalty---'))]
        try:s=[int(x) for x in d['s']]
        except Exception:continue
        if len(sh)<8 or len({e[2] for e in sh})<2 or [sum(e[1]==i for e in go) for i in(0,1)]!=s:continue
        ko=d['ko']
        if any(x is None for x in ko[:3]):
            o=find(d['id'],d['date'])
            if o:ko=[am(x) for x in o[0]]+[2.5 if all(o[1]) else None]+[am(x) for x in o[1]]
        L=lam(ko)
        if L:out.append((d['date'],d['l'],L,ev,go,sh,s,f))
    return sorted(out,key=lambda z:z[0])
if __name__=='__main__':
    D=load();n=len(D);cut=next(i for i,z in enumerate(D) if z[0]>='2026-07-15');print('matches',n,'test from',D[cut][0])
    c={}
    for d in D[:cut]:
        for e in d[5]:
            k=e[4][:2];c.setdefault(k,[0,0]);c[k][0]+=e in d[4];c[k][1]+=1
    XG={k:(v[0]+.1*20)/(v[1]+20) for k,v in c.items()};print('xG by zone',{k:(round(XG[k],3),c[k][1]) for k in sorted(c)})
    R=[]
    for mi,(date,l,L,ev,go,sh,s,f) in enumerate(D):
        for h,t in((1,0),(1,10),(1,20),(1,30),(1,40),(2,45),(2,52),(2,60),(2,67),(2,75),(2,82),(2,88)):
            bef=lambda e:e[2]<h or(e[2]==h and e[3]<=t)
            g=[sum(bef(e) and e[1]==i for e in go) for i in(0,1)];one,two=frac(h,t);done=1-SH*one-(1-SH)*two;row=[]
            rec=lambda e:bef(e) and e[3]>t-15 and (e[2]==h or t<60)
            nx=[(e[2],e[3],e[1]) for e in go if not bef(e)];nx=min(nx)[2] if nx else 2
            t2=(h,t+15) if h==2 else ((1,t+15) if t+15<=47 else (2,t+13));soon=lambda e:not bef(e) and (e[2]<t2[0] or e[2]==t2[0] and e[3]<=t2[1])
            for i in(0,1):
                S=[e for e in sh if bef(e) and e[1]==i];r=[e for e in S if rec(e)]
                row.append([L[i],sum(XG.get(e[4][:2],.1) for e in S),len(S),sum(XG.get(e[4][:2],.1) for e in r),len(r),sum(bef(e) and e[1]==i and e[0]=='red-card' for e in ev),g[i],s[i]-g[i],int(any(soon(e) and e[1]==i for e in go)),sum(e in go or e[0]=='shot-on-target' for e in S)])
            R.append([mi,h,t,one,two,done,nx]+row[0]+row[1])
    np.save('bt.npy',np.array(R,float));json.dump([D[cut][0],cut,[d[1] for d in D],[d[0] for d in D]],open('bt.json','w'))
