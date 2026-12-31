# python timesfm_qayda.py FORECASTS.npz 0,1,2,3,4,5,6
# rules "when A and B, then the result comes more often than its price says", A always a TimesFM signal. Found before July 2023, checked after. Seeds 1.. = results drawn from the prices: what luck alone gives
import os;os.environ['OMP_NUM_THREADS']='1'
import sys,csv,glob,numpy as np,datetime as D
src=sys.argv[1];seeds=[int(v) for v in sys.argv[2].split(',')];Z=np.load('ds3.npz');r=Z['rows'];X=Z['ctx'][:,:,[0,1,4],:128];q=np.load(src);I=np.sort(q['ids']);F=q['res'].reshape(len(q['ids']),2,-1,2)[np.argsort(q['ids'])];r=r[I];X=X[I]
d,x,y,lh,la=r[:,:5].T;P,U,E,O=r[:,5:8],r[:,8:10],r[:,10:13],r[:,13:18];cut=D.date(2023,7,1).toordinal();tr=d<cut;n=len(d);Q=np.c_[P,U];N,B=[],[]
def add(k,v,cs=(.1,.25,.75,.9)):
    t=np.quantile(v[tr],cs)
    for a,b in((k+' lowest 10%',v<=t[0]),(k+' low 25%',v<=t[1]),(k+' high 25%',v>=t[2]),(k+' highest 10%',v>=t[3])):N.append(a);B.append(b)
w=.5**(np.arange(127,-1,-1)/10);m=~np.isnan(X);A=(np.where(m,X,0)*w).sum(-1)/(m*w).sum(-1);nm=['scoring','letting in','strength'];S2=['home','away']
f=F[...,0]
for j in(0,1):
    for s in range(3):add(f'TimesFM {S2[j]} {nm[s]}',f[:,j,s]);add(f'TimesFM minus average {S2[j]} {nm[s]}',f[:,j,s]-A[:,j,s])
for s in range(3):add(f'TimesFM home minus away {nm[s]}',f[:,0,s]-f[:,1,s])
add('TimesFM total goals above expected',f[:,:,0].sum(1)+f[:,:,1].sum(1));gap=np.log(P[:,0]/P[:,2])-.35-(f[:,0,2]-f[:,1,2]);add('price stronger than TimesFM (home)',gap)
nt=len(N)
for j in(0,1):
    for s in range(3):add(f'average {S2[j]} {nm[s]}',A[:,j,s])
for k,c in(('home',0),('away',2)):
    for a,b in((0,.18),(.18,.25),(.25,.33),(.33,.4),(.4,.5),(.5,.6),(.6,.72),(.72,1)):N.append(f'{k} chance {a}-{b}');B.append((P[:,c]>=a)&(P[:,c]<b))
    N+=[k+' price shortened 2+',k+' price drifted 2+'];B+=[P[:,c]-E[:,c]>=.02,P[:,c]-E[:,c]<=-.02]
for a,b in((0,.42),(.42,.48),(.48,.54),(.54,.6),(.6,1)):N.append(f'over 2.5 chance {a}-{b}');B.append((U[:,0]>=a)&(U[:,0]<b))
mo=np.array([D.date.fromordinal(int(v)).month for v in d]);wd=(d.astype(int)%7)
for k,v in(('Aug-Sep',(8,9)),('Oct-Nov',(10,11)),('December',(12,)),('Jan-Feb',(1,2)),('March',(3,)),('Apr-May',(4,5))):N.append(k);B.append(np.isin(mo,v))
N+=['midweek','any'];B+=[np.isin(wd,(2,3,4)),np.ones(n,bool)]
B=np.array(B,np.float32);bt=['home win','draw','away win','over 2.5','under 2.5']
Bt,Bv=B[:,tr],B[:,~tr];ct,cv=Bt[:nt]@Bt.T,Bv[:nt]@Bv.T;ok=(ct>=400)&(cv>=250)&(np.arange(nt)[:,None]<np.arange(len(N))[None])
print(src,'matches',n,'checked on',(~tr).sum(),'rules',5*ok.sum())
for sd in seeds:
    if sd:
        g=np.random.default_rng(sd);u=g.random(n);W=np.where(u<P[:,0],0,np.where(u<P[:,0]+P[:,1],1,2));ov=g.random(n)<U[:,0]
    else:W=np.where(x>y,0,np.where(x==y,1,2));ov=x+y>2
    R=[];pick=0
    for k in range(5):
        h=(W==k) if k<3 else(ov==(k==3));p=Q[:,k];e=(h-p).astype(np.float32);v=(p*(1-p)).astype(np.float32);b=(h*O[:,k]).astype(np.float32)
        z=lambda M,s:((M[:nt]*e[s])@M.T)/np.sqrt((M[:nt]*v[s])@M.T+1e-9);a,c=z(Bt,tr),z(Bv,~tr);g1=ok&(a>=2.8);pick+=g1.sum()
        for i,j in np.argwhere(g1&(c>=1.64)):
            M=(B[i]*B[j]).astype(bool);T=M&~tr;R.append((c[i,j],N[i],N[j],bt[k],T.sum(),p[T].mean()*100,h[T].mean()*100,b[M&tr].mean()*100,b[T].mean()*100,196*b[T].std()/T.sum()**.5))
    print('REAL ' if not sd else f'luck {sd}','found',pick,'held',len(R),'and paid 100+',sum(t[8]>100 for t in R),flush=True)
    if not sd:
        for t in sorted(R,reverse=True)[:8]:print('    z%.1f [%s] + [%s] -> %s: %d matches, price says %.1f came %.1f, back before %.0f after %.0f +-%.0f'%t)
