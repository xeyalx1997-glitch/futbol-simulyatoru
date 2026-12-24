# How often the leading side scores next, by the gap between the teams (needs feat.npz from goster.py)
import numpy as np
z=np.load('feat.npz');A,te=z['A'],z['te']
for nm,T in(('NEW matches',te),('all matches',te|True)):
    a=A[T];H=a[a[:,3]==0];W=a[a[:,3]==1];assert (H[:,-1]==W[:,-1]).all() and (H[:,2]==W[:,2]).all()
    n0,n1,nx=H[:,12],H[:,13],H[:,14];none=1-n0-n1;f=n0>=n1;hi,lo=np.where(f,n0,n1),np.where(f,n1,n0);G=nx>=0;fv=np.where(f,nx==1,nx==0);dg=G&~fv
    F15,D15=np.where(f,H[:,6],W[:,6]),np.where(f,W[:,6],H[:,6]);tot=((H[:,6]+W[:,6])>0)
    print(nm,len(H),'sanity: min none',none.min().round(3))
    for t,v in(('POINT GAP (as shown)',hi-lo),('TWO-WAY GAP',(hi-lo)/(hi+lo))):
        print(t)
        for x,y in((0,.1),(.1,.2),(.2,.3),(.3,.4),(.4,.5),(.5,.6),(.6,1)):
            k=(v>=x)&(v<y)
            if k.sum()>60:print(f'  {x:.1f}-{y:.1f} n {k.sum():6} games {len(np.unique(H[k][:,-1])):5} next: fav {fv[k].mean():.3f} (said {hi[k].mean():.3f}) dog {dg[k].mean():.3f} ({lo[k].mean():.3f}) none {(~G[k]).mean():.3f} | when a goal came: fav {fv[k].sum()/G[k].sum():.3f} | 15min: fav {F15[k].mean():.3f} dog {D15[k].mean():.3f} any {tot[k].mean():.3f}')
