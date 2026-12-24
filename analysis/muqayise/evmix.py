exec(open('ev.py').read().split("rg=np.random")[0])
out={}
MK={'1':lambda i,j:i>j,'2':lambda i,j:i<j,'1X':lambda i,j:i>=j,'X2':lambda i,j:i<=j,'12':lambda i,j:i!=j,'o1':lambda i,j:i+j>1,'u4':lambda i,j:i+j<5,'hs':lambda i,j:i>0,'as':lambda i,j:j>0,'h2':lambda i,j:i<3,'a2':lambda i,j:j<3}
for nm in('ALL+NEW own','ALL+NEW+odds'):
    p=PP[nm];m=MM[nm];mx=p.max(1);h=AC[nm];rel=[]
    for lo,hi in((.33,.4),(.4,.45),(.45,.5),(.5,.55),(.55,.6),(.6,.65),(.65,.7),(.7,.75),(.75,1)):
        q=(mx>=lo)&(mx<hi);rel.append([lo,hi,int(q.sum()),round(float(mx[q].mean()),3),round(float(h[q].mean()),3)])
    mk={}
    for k,f in MK.items():
        t=f(hs,as_);v=m[:,f(I,J)].sum(1);q=v>=.9;mk[k]=[int(q.sum()),round(float(t[q].mean()),3) if q.any() else None,round(float(v[q].mean()),3) if q.any() else None]
    top=np.argsort(-m.reshape(n,-1),1)[:,:3];s3=float((top==(np.minimum(hs,10)*11+np.minimum(as_,10))[:,None]).any(1).mean())
    out[nm]=dict(rel=rel,mk=mk,n=n,acc=float(h.mean()),s3=s3,home=float((y==0).mean()),modacc=float(h.mean()),bookacc=float(AC['BOOKMAKER'].mean()));print(nm,out[nm])
e=out['ALL+NEW own'];e['oddacc']=out['ALL+NEW+odds']['acc'];json=__import__('json');json.dump(e,open('mix.json','w'))
