# Walk forward: refit every 7 days on earlier games only, forecast the next 7 days
from model import*
import sys,pickle
G=load(False);w=int(sys.argv[1]);n=int(sys.argv[2]);out={}
st=np.arange(20811-16*7,20811,7.)
for now in st[w::n]:
    m=fit(G,now,150,6)
    for g in G:
        if now<=g[0]<now+7:
            a=[m['n'][m['T'][t]] if t in m['T'] else 0 for t in g[1:3]]
            if min(a)>=3:
                l,q=m['lam'](g[1],g[2],g[5]);out[g]=(l,q,min(a))
pickle.dump(out,open(f'roll{w}.pkl','wb'));print(w,len(out),len(G),G[0][0])
