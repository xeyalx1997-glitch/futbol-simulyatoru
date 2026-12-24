import os,sys,collections,numpy as np;os.chdir('cmp');sys.path.insert(0,'.')
exec(open('ev.py').read().split("print('matches'")[0])
P0=PP['ALL+NEW own'];M0=MM['ALL+NEW own'];I_,J_=np.indices(M0.shape[1:]);L=np.stack([(M0*I_).sum((1,2)),(M0*J_).sum((1,2))],1);q=1/np.array([r[9] for r in R],float);lo=np.full(len(q),.8);hi=np.full(len(q),1.6)
for _ in range(30):k=(lo+hi)/2;s=(q**k[:,None]).sum(1);lo=np.where(s>1,k,lo);hi=np.where(s>1,hi,k)
pw=q**k[:,None];from math import lgamma
K_=np.arange(11);LF_=np.array([lgamma(i+1) for i in K_]);I,J=np.indices((11,11))
def mat(a,b):
    m=np.exp(K_*np.log(a[:,None])-a[:,None]-LF_)[:,:,None]*np.exp(K_*np.log(b[:,None])-b[:,None]-LF_)[:,None,:];r=-.06;m[:,0,0]*=1-a*b*r;m[:,0,1]*=1+a*r;m[:,1,0]*=1+b*r;m[:,1,1]*=1-r;return m/m.sum((1,2),keepdims=True)
g=.1*(P0[:,0]-P0[:,2])+.9*(pw[:,0]-pw[:,2]);s=L.sum(1);lo=np.full(len(s),-3.);hi=-lo
for _ in range(24):z=(lo+hi)/2;a=s/(1+np.exp(-z));m=mat(a,s-a);d=m[:,I>J].sum(1)-m[:,I<J].sum(1);lo=np.where(d<g,z,lo);hi=np.where(d<g,hi,z)
h=np.array([r[4] for r in R]);w=np.array([r[5] for r in R]);K={}
if len(sys.argv)>1:m=mat(L[:,0],L[:,1])
def add(n,f):K.setdefault(n,[]).append((m[:,f(I,J)].sum(1),f(h,w)))
add('win',lambda i,j:i>j);add('win',lambda i,j:i<j);add('draw',lambda i,j:i==j);add('not lose',lambda i,j:i>=j);add('not lose',lambda i,j:i<=j)
for l in(1.5,2.5,3.5,4.5):add(f'over {l}',lambda i,j:i+j>l);add(f'under {l}',lambda i,j:i+j<l)
add('both score',lambda i,j:(i>0)&(j>0));add('team scores',lambda i,j:i>0);add('team scores',lambda i,j:j>0)
print('matches',len(R))
for n,L_ in K.items():
    p=np.concatenate([x[0] for x in L_]);y_=np.concatenate([x[1] for x in L_]);o=[f'all said {p.mean()*100:.0f} came {y_.mean()*100:.0f}']
    for a_,b_ in((.5,.65),(.65,.8),(.8,1.01)):
        z=(p>=a_)&(p<b_);o.append(f'{int(a_*100)}+: n {z.sum()} said {p[z].mean()*100:.1f} came {y_[z].mean()*100:.1f}' if z.sum()>19 else f'{int(a_*100)}+: n {z.sum()}')
    print(f'{n:12}',' | '.join(o))
p=np.concatenate([x[0] for x in K['win']]);y_=np.concatenate([x[1] for x in K['win']]);lg=np.array([r[1] for r in R]*2);z=p>=.6;c=collections.Counter(lg[z])
print('win 60+ home',y_[:len(R)][z[:len(R)]].mean().round(3),z[:len(R)].sum(),'away',y_[len(R):][z[len(R):]].mean().round(3),z[len(R):].sum());print('win 60+ by league',[(l,n,round(y_[z&(lg==l)].mean()*100),round(p[z&(lg==l)].mean()*100)) for l,n in c.most_common(12)])
