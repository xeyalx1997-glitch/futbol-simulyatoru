# How much weight should the odds get, and how is the bookmaker's margin best removed? 1X2, seasons kept apart
import sys,datetime as dt,numpy as np
sys.path.insert(0,'pipeline');import model as Mo
R=Mo.load();out=Mo.run(R)[0];I=[i for i,r in enumerate(R) if r[8] and r[0].year>=2019 and out[i][2]>=8];O=np.array([out[i][:2] for i in I]);P=Mo.probs(O[:,0],O[:,1],-.06)[0];y=np.array([0 if R[i][4]>R[i][5] else 1 if R[i][4]==R[i][5] else 2 for i in I]);D=np.array([R[i][0].toordinal() for i in I]);q=1/np.array([R[i][8] for i in I]);print('n',len(I),'margin %.3f'%(q.sum(1).mean()-1))
prop=q/q.sum(1,keepdims=True);lo=np.full(len(q),.8);hi=np.full(len(q),1.6)
for _ in range(30):k=(lo+hi)/2;s=(q**k[:,None]).sum(1);lo=np.where(s>1,k,lo);hi=np.where(s>1,hi,k)
pw=q**k[:,None];pw/=pw.sum(1,keepdims=True);n=np.arange(len(y));l=lambda p:-np.log(p[n,y])
for a,b in(((2019,1,1),(2023,7,1)),((2023,7,1),(2025,7,1)),((2025,7,1),(2027,1,1))):
    z=(D>=dt.date(*a).toordinal())&(D<dt.date(*b).toordinal());b0=l(.25*P+.75*prop);print(a[0],b[0],'n',z.sum())
    for nm,B in(('proportional',prop),('power',pw)):
        for w in(0,.5,.75,.85,.9,.95,1.):
            p=(1-w)*P+w*B;d=(l(p)-b0)[z];c=p.max(1);s=z&(c>=.65);h=p.argmax(1)==y;print(f'  {nm:12} odds {w:.2f}: logloss {l(p)[z].mean():.5f} vs now {d.mean():+.5f} ±{1.96*d.std()/len(d)**.5:.5f} right {h[z].mean()*100:.2f} | 65+ n {s.sum()} said {c[s].mean()*100:.1f} came {h[s].mean()*100:.1f}')

# --- merged model (scratch rows of 4,129 matches), totals and line-up effect, live check: one-off research, kept for reference
