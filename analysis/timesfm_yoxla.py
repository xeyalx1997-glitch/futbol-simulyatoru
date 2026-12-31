# Does Google's TimesFM 2.5 (time-series model, Apache-2.0 weights) add anything to our percentages? Result: no (analysis/arasdirma.md)
#   python timesfm_yoxla.py data | run | judge     in a folder with data/ (pipeline/run.sh), odds/ (football-data.co.uk E0_2021.csv ...) and
#   w/model.safetensors (huggingface.co/google/timesfm-2.5-200m-pytorch); needs numpy, scikit-learn and timesfm[torch]
import sys
def data():
    import sys,csv,glob,datetime as D,collections,numpy as np,os
    sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pipeline'));sys.dont_write_bytecode=True
    import model as M
    R=[r for r in M.load() if r[0]>=D.date(2012,7,1)];out,_,_=M.run(R);n=len(R)
    C={}
    for f in glob.glob('odds/*_*.csv'):
        for r in csv.DictReader(open(f,encoding='utf-8-sig',errors='ignore')):
            try:
                d=r['Date'];d=D.datetime.strptime(d,'%d/%m/%Y' if len(d)==10 else '%d/%m/%y').date();s=lambda t:M.SAME.get(t.strip(),t.strip())
                c=[float(r['AvgC'+k]) for k in('H','D','A','>2.5','<2.5')];e=[float(r['Avg'+k]) for k in('H','D','A')]
                if min(c+e)>1:C[d,r['Div'],s(r['HomeTeam']),s(r['AwayTeam'])]=c+e
            except(KeyError,ValueError,TypeError):pass
    def fair(o):
        q=1/np.array(o);lo,hi=.3,3.
        for _ in range(35):
            m=(lo+hi)/2
            if (q**m).sum()>1:lo=m
            else:hi=m
        p=q**m;return p/p.sum()
    H=collections.defaultdict(lambda:[[] for _ in range(5)]);CT=128;rows=[];ctx=[];HA=.35
    for i,r in enumerate(R):
        d,lg,h,a,x,y,sh,sa,od=r;c=C.get((d,lg,h,a)) or (C.get((d-D.timedelta(1),lg,h,a)) or C.get((d+D.timedelta(1),lg,h,a)));ct=M.CTRY.get(lg,lg);kh,ka=(ct,h),(ct,a);lh,la=out[i][:2]
        if c and d>=D.date(2020,7,1) and min(len(H[kh][0]),len(H[ka][0]))>=32:
            rows.append([d.toordinal(),x,y,lh,la]+list(fair(c[:3]))+list(fair(c[3:5]))+list(fair(c[5:8]))+c[:5]);z=np.zeros((2,5,CT),np.float32)
            for j,k in enumerate((kh,ka)):
                for s in range(5):v=H[k][s][-CT:];z[j,s,-len(v):]=v;z[j,s,:-len(v)]=np.nan
            ctx.append(z)
        p=fair(od) if od else None;w=M.P['ks'];l=.32;gx=x if sh is None or sa is None else (1-w)*x+w*sh*l;gy=y if sh is None or sa is None else (1-w)*y+w*sa*l
        m=np.log(p[0]/p[2]) if p is not None else np.log((lh+.1)/(la+.1))*1.4
        for k,v in((kh,(gx-lh,gy-la,gx,gy,m-HA)),(ka,(gy-la,gx-lh,gy,gx,-m+HA))):
            for s in range(5):H[k][s].append(v[s])
    rows=np.array(rows);ctx=np.array(ctx);np.savez('ds.npz',rows=rows,ctx=ctx);print(rows.shape,ctx.shape,D.date.fromordinal(int(rows[0,0])),D.date.fromordinal(int(rows[-1,0])))
    for y in range(2020,2027):
        a=D.date(y,7,1).toordinal();print(y,((rows[:,0]>=a)&(rows[:,0]<a+365)).sum(),end='; ')
def run():
    import time,numpy as np,torch,timesfm,os
    torch.set_num_threads(4);X=np.load('ds.npz')['ctx'][:,:,[0,1,4]];N=len(X);order=np.random.default_rng(1).permutation(N)
    m=timesfm.TimesFM_2p5_200M_torch(torch_compile=False);m.model.load_checkpoint('w/model.safetensors',torch_compile=False)
    class Z0(torch.nn.Module):
        def forward(self,x):return x.new_zeros(*x.shape[:-1],10240)
    m.model.output_projection_quantiles=Z0();B=192;m.compile(timesfm.ForecastConfig(max_context=128,max_horizon=8,normalize_inputs=True,per_core_batch_size=B,force_flip_invariance=False,infer_is_positive=False))
    r=[];t=last=time.time()
    def save():
        np.savez('tmp.npz',ids=order[:32*len(r)][:N],res=np.concatenate(r));os.replace('tmp.npz','fc.npz')
    for k in range(0,N,32):
        J=order[k:k+32]
        with torch.inference_mode(),torch.autocast('cpu',torch.bfloat16):p=m.forecast(8,[v[~np.isnan(v)] for v in X[J].reshape(-1,128)])[0].reshape(len(J),2,3,8)
        r.append(np.stack([p[...,0],p[...,:5].mean(-1)],-1).astype(np.float32))
        if time.time()-last>40:last=time.time();save();print(k+32,'of',N,round(last-t),'s',flush=True)
    save();print('DONE',N,round(time.time()-t),'s')
def judge():
    # trained on matches before 1 July 2024, judged on later ones. TimesFM's numbers against the same series summed up by plain averages
    import numpy as np,datetime as D,sys
    from sklearn.linear_model import LogisticRegression as LR
    from sklearn.preprocessing import StandardScaler as SS
    from sklearn.pipeline import make_pipeline as mk
    Z=np.load('ds.npz');q=np.load('fc.npz');I=q['ids'];T=q['res'];r=Z['rows'][I];X=Z['ctx'][I][:,:,[0,1,4]];n=len(I)
    d,x,y,lh,la=r[:,:5].T;P,U,E,O=r[:,5:8],r[:,8:10],r[:,10:13],r[:,13:18];W=np.where(x>y,0,np.where(x==y,1,2));ov=(x+y>2).astype(int)
    def ew(h):
        w=.5**(np.arange(127,-1,-1)/h);m=~np.isnan(X);return(np.where(m,X,0)*w).sum(-1)/(m*w).sum(-1)
    A=np.stack([ew(3),ew(10),ew(30)],-1).reshape(n,-1);F=T.reshape(n,-1);lo=np.log
    tr=d<D.date(2024,7,1).toordinal();te=~tr;print('matches',n,'judged',te.sum())
    nx=X[...,-1];print('series forecast check (correlation with what really came), TimesFM / average of 10 / of 30')
    real=[x-lh,y-la,y-la,x-lh]
    for j,(s,k) in enumerate(((0,0),(0,1),(1,0),(1,1))):print('  ',['home scored','home let in','away scored','away let in'][j],*[round(np.corrcoef(v[te],real[j][te])[0,1],4) for v in(T[:,s,k,0],T[:,s,k,1],A.reshape(n,2,3,3)[:,s,k,1],A.reshape(n,2,3,3)[:,s,k,2])])
    own=np.c_[lo(lh),lo(la),lh+la];late=np.c_[lo(P),lo(U)];early=np.c_[lo(E),lo(U)]
    rng=np.random.default_rng(0)
    def fit(B,y):
        m=mk(SS(),LR(C=.02,max_iter=400)).fit(B[tr],y[tr]);return m.predict_proba(B[te])
    L=lambda p,y:-lo(p[np.arange(len(y)),y])
    for name,B in(('no odds, our rating',own),('early odds',early),('closing odds',late)):
        for t,yy in(('1X2',W),('over 2.5',ov)):
            base=fit(B,yy);l0=L(base,yy[te]);print(f'{name:20} {t:8} base {l0.mean():.5f}',end='')
            R={}
            for k,G in(('averages',A),('TimesFM',F),('both',np.c_[A,F])):
                p=fit(np.c_[B,G],yy);R[k]=(p,L(p,yy[te]));v=l0-R[k][1];print(f' | {k} {1e5*v.mean():+.0f} +-{1.96e5*v.std()/len(v)**.5:.0f}',end='')
            v=R['averages'][1]-R['both'][1];print(f' | TimesFM beyond averages {1e5*v.mean():+.0f} +-{1.96e5*v.std()/len(v)**.5:.0f} (x 0.00001)')
            if t=='1X2':
                for k,p in(('base',base),('TimesFM',R['TimesFM'][0]),('averages',R['averages'][0])):
                    g=p.argmax(1)==W[te];s=np.maximum(p[:,0],p[:,2])>=.65;h=np.where(p[:,0]>p[:,2],0,2)==W[te];o=np.where(p[:,0]>p[:,2],O[te,0],O[te,2]);print(f'      {k:9} favourite right {100*g.mean():.2f}%, win 65%+: {s.sum()} matches, came {100*h[s].mean():.1f}%, back {100*(h*o)[s].mean():.1f} of 100')
{'data':data,'run':run,'judge':judge}[sys.argv[1]]()
