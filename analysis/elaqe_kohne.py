# The rules found by elaqe_axtar.py on seasons they had not seen, 2005/06-2018/19:  python3 elaqe_kohne.py DIR   (football-data.co.uk files E0_0506.csv ...)
import sys,csv,glob,os,numpy as np,datetime as D,collections
EF=collections.defaultdict(list)
def fair(O):
    q=1/np.array(O);lo=np.full(len(q),.3);hi=np.full(len(q),3.)
    for _ in range(35):m=(lo+hi)/2;s=(q**m[:,None]).sum(1);lo=np.where(s>1,m,lo);hi=np.where(s>1,hi,m)
    p=q**m[:,None];return p/p.sum(1,keepdims=True)
def num(x):
    try:v=float(x);return v if v>0 else None
    except(TypeError,ValueError):return None
R=[]
for f in glob.glob(sys.argv[1]+'/*.csv'):
    l,y=os.path.basename(f)[:-4].split('_')
    for r in csv.DictReader(open(f,encoding='latin-1')):
        try:d=r['Date'];d=D.datetime.strptime(d,'%d/%m/%Y' if len(d)==10 else '%d/%m/%y');x,z=int(r['FTHG']),int(r['FTAG'])
        except(KeyError,ValueError,TypeError):continue
        o=[num(r.get('BbAv'+k)) for k in'HDA']
        if not all(o):o=[num(r.get('B365'+k)) for k in'HDA']
        ps=[num(r.get('PS'+k)) for k in'HDA'];pc=[num(r.get('PSC'+k)) for k in'HDA']
        try:sh=int(r['HST'])-int(r['AST'])
        except(KeyError,ValueError,TypeError):sh=None
        if all(o) and min(o)>1:R.append((d,l,int(y[:2]),r['HomeTeam'].strip(),r['AwayTeam'].strip(),x,z,o,ps if all(ps) else None,pc if all(pc) else None,sh))
R.sort(key=lambda r:r[0]);P=fair([r[7] for r in R]);tm=collections.defaultdict(set)
for r in R:tm[r[1],r[2]].update(r[3:5])
def ef(k,i,x,z,p,j):
    w=P[i] if k!='luck' else fair([R[i][9]])[0]
    for q,c,y in(('1x',w[0]+w[1],x>=z),('x2',w[1]+w[2],x<=z)):
        if c>=.645:EF[k,q].append((c,y))
T=collections.defaultdict(lambda:[0,0,0]);H=collections.defaultdict(list);K=collections.defaultdict(list)
for i,r in enumerate(R):
    d,l,y,h,a,x,z,o,ps,pc,sh=r;w=P[i];add=lambda k,j,p,od:(ef(k,i,x,z,p,j),K[k].append((p,(0 if x>z else 1 if x==z else 2)==j,od,y)))
    if l=='I2':
        if .25<=w[2]<.4:add('mid',1,w[1],o[1])
        if 0<d.weekday()<4:add('week',1,w[1],o[1])
        tb=sorted(tm[l,y],key=lambda t:(-T[l,y,t][0],-T[l,y,t][1]));N=len(tb);g=min(T[l,y,h][2],T[l,y,a][2])
        if g>=6 and N*.35<tb.index(h)+1<=N*.7 and tm.get((l,y-1)) and h not in tm[l,y-1]:add('new',1,w[1],o[1])
        add('I2 every match draw',1,w[1],o[1])
    if l=='E1' and len(H[l,h])>=6 and H[l,h][-1][0]>0 and .25<=w[2]<.33:add('e1',2,w[2],o[2])
    q=H[l,a][-6:]
    if ps and pc and len(q)==6 and all(v[1] is not None for v in q):
        A,B=fair([ps,pc]);
        if B[2]-A[2]>=.02:
            add('price in only',2,B[2],pc[2])
            if sum(v[1]-v[0] for v in q)>=6 and sum(v[0] for v in q)<=0:add('luck',2,B[2],pc[2])
    H[l,h].append((x-z,sh));H[l,a].append((z-x,None if sh is None else -sh))
    for t,g in((h,x-z),(a,z-x)):k=T[l,y,t];k[0]+=3*(g>0)+(g==0);k[1]+=g;k[2]+=1
print('old matches',len(R))
for k,v in K.items():
    p,y,o,_=map(np.array,zip(*v));y=y.astype(float);r=y*o;print(f'{k:20} n{len(v)} said {100*p.mean():.1f} came {100*y.mean():.1f} z {(y-p).sum()/np.sqrt((p*(1-p)).sum()):.1f} back {100*r.mean():.1f} +- {196*r.std()/len(v)**.5:.0f}')

for k,v in K.items():print(k,len(v),'hits',sum(a[1] for a in v))
for k,v in sorted(EF.items()):
    c,y=map(np.array,zip(*v));print(k,len(v),f'said {100*c.mean():.1f} came {100*y.mean():.1f}')
