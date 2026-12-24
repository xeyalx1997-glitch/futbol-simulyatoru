import sys,importlib.util,pickle,json,datetime as dt,collections
import numpy as np
from model import *
SET=json.load(open('settings.json'));b=SET['fit']['b'];bf=SET['ev']['bf'];rho=SET['fit']['rho']
R=load();pv=dict(P);pv['kh']=0;oa,_,_=run(R);ov,_,_=run(R,pv,True)
sp=importlib.util.spec_from_file_location('m2','../misli/model.py');m2=importlib.util.module_from_spec(sp);sp.loader.exec_module(m2)
import os;os.chdir('../misli');MG=m2.load(False);roll={}
for i in range(4):roll.update(pickle.load(open(f'roll{i}.pkl','rb')))
os.chdir('../cmp')
ep=dt.date(1970,1,1);day=collections.defaultdict(list)
for g in MG:day[int(g[0]),g[3],g[4]].append(g)
idx=[i for i,r in enumerate(R) if r[0]>=dt.date(2026,1,25)]
V=collections.defaultdict(collections.Counter);N=collections.Counter()
ck=lambda r,t:(CTRY.get(r[1],r[1]),t)
def cand(r):
    d=(r[0]-ep).days;return [g for k in(-1,0,1) for g in day.get((d+k,r[4],r[5]),[])]
for i in idx:
    r=R[i];N[ck(r,r[2])]+=1;N[ck(r,r[3])]+=1;c=cand(r)
    for t in{g[1] for g in c}:V[ck(r,r[2])][t]+=1
    for t in{g[2] for g in c}:V[ck(r,r[3])][t]+=1
mp={}
for t,c in V.items():
    q=c.most_common(2)
    if q[0][1]>=max(3,.6*N[t]) and(len(q)<2 or q[1][1]<.7*q[0][1]):mp[t]=q[0][0]
print('teams mapped',len(mp),'of',len(V))
H=collections.defaultdict(list);rows=[];tot=0;t0=dt.date(2026,9,3)
for i,r in enumerate(R):
    k=(CTRY.get(r[1],r[1]),r[2],r[3]);x,y=oa[i],ov[i]
    if r[0]>=t0:
        tot+=1;h,a=mp.get(ck(r,r[2])),mp.get(ck(r,r[3]));g=[g for g in cand(r) if g[1]==h and g[2]==a]
        if g and g[0] in roll and y[2]>=5 and x[2]>=5:
            hh=H[k];z=.02*(sum(hh[-5:])/(len(hh[-5:])+3) if hh else 0)
            dl=b[1]*(y[0]-y[1])/2+bf*(y[5]-y[6])/2+z;V1=(y[0]*math.exp(b[0]+dl),y[1]*math.exp(b[0]-dl))
            dl=b[1]*(x[0]-x[1])/2+b[2]*(x[5]-x[6])/2;A1=(x[0]*math.exp(b[0]+dl),x[1]*math.exp(b[0]-dl))
            q=roll[g[0]];rows.append((r[0].toordinal(),r[1],r[2],r[3],r[4],r[5],V1,A1,q[:2],r[8],q[2]))
    H[k]=(H[k]+[(r[4]-r[5])-(x[0]-x[1])])[-6:]
print('site games since',t0,tot,'matched',len(rows));pickle.dump(rows,open('rows.pkl','wb'))
print(collections.Counter(x[1] for x in rows).most_common())
