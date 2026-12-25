# What the page's selector (50 / 65 / 80 / 90%+, kind) lists, and how often it came true. The same rule as pick() in model.js, one forecast of a
# kind per match. Win: the likelier side. "Does not lose": the same side, win or draw. Goals: the hardest goal line that still reaches the chosen
# chance, in the order of GOAL. All kinds: win, goals, and "does not lose" where the win itself is not listed. The printed "page" line is REC in model.js.
# Usage: SECIM=a.npz python3 analysis/bazar_yoxla.py ... ; SECIM=b.npz python3 analysis/kubok_yoxla.py ... ; python3 analysis/secim.py a.npz b.npz
import sys,json,numpy as np
KIND={'1':lambda i,j:i>j,'x':lambda i,j:i==j,'2':lambda i,j:i<j,'1x':lambda i,j:i>=j,'x2':lambda i,j:i<=j,'o1.5':lambda i,j:i+j>1,'o2.5':lambda i,j:i+j>2,'o3.5':lambda i,j:i+j>3,'u2.5':lambda i,j:i+j<3,'u3.5':lambda i,j:i+j<4,'b':lambda i,j:(i>0)&(j>0),'h':lambda i,j:i>0,'a':lambda i,j:j>0}
GOAL=['o3.5','u2.5','o2.5','b','u3.5','o1.5','h','a'];NAMES=list(KIND);TH=(.5,.65,.8,.9)
def chances(M):
    I,J=np.indices(M.shape[1:]);return np.stack([M[:,f(I,J)].sum(1) for f in KIND.values()],1)
def save(path,**groups):
    # groups: name -> (score tables, home goals, away goals)
    o={}
    for k,(M,H,A) in groups.items():o[k+'_p']=np.concatenate([chances(M[i:i+8000]) for i in range(0,len(M),8000)]).astype('f4');o[k+'_s']=np.stack([H,A],1).astype('i2')
    np.savez(path,**o)
def pick(P,S,kind,t):
    # compared the way the page shows it: 64.6% is shown as 65% and counts as 65%+
    P,Q=np.round(P*100),P;t*=100;y=np.stack([f(S[:,0],S[:,1]) for f in KIND.values()],1);ix=NAMES.index;n=len(P);r=np.arange(n);home=P[:,ix('1')]>=P[:,ix('2')];w=np.where(home,ix('1'),ix('2'));d=np.where(home,ix('1x'),ix('x2'))
    g=np.full(n,-1)
    for k in reversed(GOAL):g=np.where(P[:,ix(k)]>=t,ix(k),g)
    both=(P[:,ix('h')]>=t)&(P[:,ix('a')]>=t);last=np.isin(g,(ix('h'),ix('a')));g=np.where(both&last,np.where(P[:,ix('h')]>=P[:,ix('a')],ix('h'),ix('a')),g)
    ok=lambda c:(c>=0)&(P[r,c]>=t);none=np.full(n,-1)
    c={'w':np.where(ok(w),w,none),'n':np.where(ok(d),d,none),'g':g};L=[(c['w'],None),(c['n'],c['w']<0),(c['g'],None)] if kind=='all' else [(c[kind],None)];out=[]
    for q,only in L:z=(q>=0)&(True if only is None else only);out.append((Q[r,q][z],y[r,q][z],q[z]))
    return[np.concatenate(v) for v in zip(*out)]
if __name__=='__main__':
    Z={}
    for f in sys.argv[1:]:
        q=np.load(f)
        for k in q.files:
            if k.endswith('_p'):Z[k[:-2]]=(q[k],q[k[:-2]+'_s'])
    print('groups',{k:len(v[0]) for k,v in Z.items()});last=[v for k,v in Z.items() if k.endswith('final')];P=np.concatenate([v[0] for v in last]);S=np.concatenate([v[1] for v in last]);Z['TOGETHER']=(P,S);out={}
    for g,(P,S) in Z.items():
        print(f'--- {g}: {len(P)} matches')
        for kind in('all','w','n','g'):
            L=[]
            for t in TH:p,y,c=pick(P,S,kind,t);L.append((len(p),p.mean()*100 if len(p) else 0,y.mean()*100 if len(p) else 0))
            print(f'   {kind:4}',' | '.join(f'{int(t*100)}+: {n} of {len(P)}, said {a:.1f} came {b:.1f}' for t,(n,a,b) in zip(TH,L)))
            if g=='TOGETHER':out[kind]=[round(b) for n,a,b in L]
    print('goal lines chosen at 65+',dict(zip(*[x.tolist() for x in np.unique(np.array(NAMES)[pick(P,S,'g',.65)[2]],return_counts=True)])));print('page:',json.dumps(out))
