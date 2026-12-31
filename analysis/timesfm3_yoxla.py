# TimesFM 3.0 on the same past matches: python timesfm3_yoxla.py O|N|U SECONDS, in the folder of timesfm_yoxla.py with weights in w3/ (evaluation only: non-commercial, non-production license)
# ds3.npz: ds.npz of timesfm_yoxla.py with 9 series a team: residuals for/against, goals for/against, strength, market log-ratio, expected for/against, home; last column = known before the match
# modes: U the three series one by one; N goals for/against and strength together, knowing our expected goals and the venue; O the same, knowing the coming match's odds too
import sys,time,numpy as np,torch,os,warnings;warnings.filterwarnings('ignore')
from timesfm3 import TimesFM3Forecaster,ModelConfig
mode,lim=sys.argv[1],float(sys.argv[2]);torch.set_num_threads(4);Z=np.load('ds3.npz');X=Z['ctx'];r=Z['rows'];late=r[:,0]>=739068   # 1 July 2024
g=np.random.default_rng(2);te=g.permutation(np.where(late)[0]);tr=g.permutation(np.where(~late)[0])[:12000];n=min(len(te),len(tr))
order=np.r_[np.c_[tr[:n],te[:n]].ravel(),te[n:]]
B=int(os.environ.get('B',64));f=TimesFM3Forecaster(ModelConfig(checkpoint_path='w3',per_core_batch_size=B,device='cpu'))
T={'U':None,'N':([2,3,4],[6,7,8]),'O':([2,3],[5,6,7,8])}[mode]
res=[];t=last=time.time();G=int(os.environ.get('G',64))
def save():np.savez(mode+'.tmp.npz',ids=order[:sum(map(len,res))],res=np.concatenate(res));os.replace(mode+'.tmp.npz',f'fc3{mode}.npz')
for k in range(0,len(order),G):
    J=order[k:k+G];c,pf=[],[]
    for z in X[J].reshape(-1,9,129):
        z=z[:,np.isnan(z[5,:]).sum():]
        if T is None:c+=[z[s,:-1] for s in(0,1,4)]
        else:c.append(z[T[0],:-1]);pf.append(z[T[1]])
    with torch.inference_mode(),torch.autocast('cpu',torch.bfloat16,enabled=not os.environ.get('FP')):
        o=list(f.predict_batch(c,horizon=1,past_future_covariates=pf or None,return_quantiles=True,use_symmetric_averaging=False,make_positive=False))
    q=np.stack([np.atleast_3d(np.asarray(x.quantiles,np.float32)).reshape(-1,9) for x in o]);res.append(np.stack([q[...,4],q.mean(-1)],-1).reshape(len(J),2,-1,2))
    if time.time()-last>40:last=time.time();save();print(mode,k+G,'of',len(order),round(last-t),'s',flush=True)
    if time.time()-t>lim:break
save();print('END',mode,sum(map(len,res)),'of',len(order),round(time.time()-t),'s')
