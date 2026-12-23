import numpy as np,json,sys
R=np.load('bt.npy');cutd,cut,lg,dt=json.load(open('bt.json'))
mi,h,t,one,two,done,nx=R[:,:7].T;A=[R[:,7:17],R[:,17:27]];te=mi>=cut;tr=~te
SH=.44;SC=np.array([[.601,.575],[.594,.59],[.545,.536],[.544,.558],[.57,.612]])
def cols(i):
    L,xg,n,xr,nr,red,g,y,soon,sot=A[i].T;return dict(L=L,xg=xg,n=n,xr=xr,nr=nr,red=red,g=g,y=y,soon=soon,sot=sot)
C=[cols(0),cols(1)];D=[C[0]['g']-C[1]['g'],C[1]['g']-C[0]['g']]
base=[];cur=[]
for i in(0,1):
    d=np.clip(D[i],-2,2).astype(int)+2;z=SC[d,i];b=C[i]['L']*(SH*one*z/SC[2,i]+z*two);base.append(b)
    n=9.2*C[i]['L']**.6;f=((4+C[i]['n'])/(4+n*done))**.139*np.where((h==1)&(t<15),1,((3+C[i]['nr'])/(3+n*15/95))**.039);f=np.where(t==0,1,f)
    cur.append(b*.8**C[i]['red']*1.21**C[1-i]['red']*f)
from math import factorial
K=9;fac=np.array([factorial(k) for k in range(K)],float)
def wdl(q0,q1,dd):
    P=np.exp(-q0)[:,None]*q0[:,None]**np.arange(K)/fac;Q=np.exp(-q1)[:,None]*q1[:,None]**np.arange(K)/fac;J=P[:,:,None]*Q[:,None,:];df=np.arange(K)[:,None]-np.arange(K)[None,:]
    w=np.zeros((len(q0),3))
    for v in np.unique(dd):
        m=dd==v;T=df+v;w[m]=np.c_[J[m][:,T>0].sum(1),J[m][:,T==0].sum(1),J[m][:,T<0].sum(1)]
    return np.clip(w/w.sum(1,keepdims=True),1e-6,1)
fin=np.sign(D[0]+C[0]['y']-C[1]['y']);res=np.where(fin>0,0,np.where(fin==0,1,2)).astype(int);nxo=np.where(nx==0,0,np.where(nx==1,2,1)).astype(int)
def nxt(q0,q1):
    Q=q0+q1;a=1-np.exp(-Q);return np.clip(np.c_[a*q0/Q,1-a,a*q1/Q],1e-6,1)
ll=lambda p,o:-np.log(p[np.arange(len(o)),o])
def rep(name,q,m=te):
    N=nxt(*q);W=wdl(q[0],q[1],D[0]);y0=[(C[i]['y']>0) for i in(0,1)];s=np.concatenate([-np.where(y0[i],np.log(1-np.exp(-q[i])+1e-9),-q[i])[m] for i in(0,1)])
    print(f"{name:26} next {ll(N,nxo)[m].mean():.5f}  final {ll(W,res)[m].mean():.5f} acc {(W.argmax(1)==res)[m].mean():.4f}  score {s.mean():.5f}");return N,W
def X(i,names):
    c,o=C[i],C[1-i];ex=9.2*c['L']**.6;lg=np.log;first=(h==1)&(t<15);s0=t==0;u=np.where(h==1,t/47,np.clip((t-45)/50,0,1));d=D[i];z=lambda v:np.where(s0,0,v)
    F=dict(sh=z(lg((4+c['n'])/(4+ex*done))),osh=z(lg((4+o['n'])/(4+9.2*o['L']**.6*done))),re=np.where(first,0,lg((3+c['nr'])/(3+ex*15/95))),
     xg=z(lg((.5+c['xg'])/(.5+c['L']*done))),oxg=z(lg((.5+o['xg'])/(.5+o['L']*done))),xr=np.where(first,0,lg((.4+c['xr'])/(.4+c['L']*15/95))),
     sot=z(lg((2+c['sot'])/(2+3.3*c['L']**.6*done))),red=c['red'],ored=o['red'],home=np.full(len(t),float(i==0)),lateu=(h==2)*u,late=(h==2)*(t>=80),h1=(h==1)*1.,
     lead2=(d>=2)*1.,trail2=(d<=-2)*1.,lead1=(d==1)*1.,trail1=(d==-1)*1.,lead3=(d>=3)*1.,trail3=(d<=-3)*1.,lvl2=((d==0)&(h==2))*1.,lt1=((d==-1)&(h==2))*u,ll1=((d==1)&(h==2))*u,ldr=((d==0)&(h==2))*u,
     fav=lg(c['L']/o['L']),favtr=lg(c['L']/o['L'])*(d<0),favld=lg(c['L']/o['L'])*(d>0),str=lg(c['L']/1.35),luck=z(c['g']-c['xg'])*1.,oluck=z(o['g']-o['xg']),tg=z(c['g']+o['g']-(c['L']+o['L'])*done))
    return np.c_[tuple([np.ones(len(t))]+[F[n] for n in names])]
def fit(names,m,l=15,B=base):
    AA=np.r_[X(0,names)[m],X(1,names)[m]];b=np.r_[B[0][m],B[1][m]];y=np.r_[C[0]['y'][m],C[1]['y'][m]];w=np.zeros(AA.shape[1]);De=np.eye(len(w))*l;De[0,0]=0
    for _ in range(12):
        mu=b*np.exp(AA@w);H=AA.T@(AA*mu[:,None])+De;w+=np.linalg.solve(H,AA.T@(y-mu)-De@w)
    return w,np.sqrt(np.diag(np.linalg.inv(H))*12)
app=lambda names,w,B=base:[B[i]*np.exp(X(i,names)@w) for i in(0,1)]
if __name__=='__main__':
    print('matches',len(lg),'test',len(lg)-cut,'from',cutd);print('uniform/prior only:');rep('pre-match only (static)',base);N,W=rep('SITE NOW',cur)
    print('minute: next acc / final acc / final logloss');
    for a,b in sorted({(x,y) for x,y in zip(h,t)}):
        m=te&(h==a)&(t==b);print(f"{int(b)}: {(N.argmax(1)==nxo)[m].mean():.3f}/{(W.argmax(1)==res)[m].mean():.3f}/{ll(W,res)[m].mean():.3f}",end='  ')
    print()
    S={'refit shots+red':['sh','re','red','ored'],'xg':['xg','red','ored'],'xg+recent xg':['xg','xr','red','ored'],'xg+sh':['xg','sh','red','ored'],'xg+sh+opp':['xg','sh','oxg','osh','red','ored'],'state/time':['sh','re','red','ored','home','lateu','late','h1','lead1','trail1','lead2','trail2','lead3','trail3','lvl2','lt1','ll1','ldr'],'fav':['xg','sh','red','ored','fav','favtr','favld','str'],
     'ALL':['xg','sh','xr','re','oxg','red','ored','home','lateu','late','h1','lead1','trail1','lead2','trail2','lead3','trail3','lvl2','lt1','ll1','ldr','fav','favtr','favld','str','tg']}
    for k,v in S.items():
        w,se=fit(v,tr);rep(k,app(v,w));print('    ',' '.join(f'{n}={a:.2f}±{b:.2f}' for n,a,b in zip(['int']+v,w,se)))
