exec(open('rule.py').read().split("def first(k):")[0].rsplit("ord_=",1)[0])
from collections import Counter
N_=len(g)
from hp import load as hl
import bisect
H=hl();key={(x['d'],x['n'][0]):k for k,x in enumerate(H)};mp=[key.get((q['d'],q['n'][0])) for q in D];print('matched',sum(v is not None for v in mp),'of',len(D))
cut=min(D[q]['d'] for q in set(g[te].tolist()))
XZ={}
for x in H:
    if x['d']<cut:
        for s_ in x['s']:
            v=XZ.setdefault((s_[4],s_[6],s_[8],s_[7]),[0,0]);v[0]+=1;v[1]+=s_[3]
xq=lambda s_:((lambda v:(v[1]+2)/(v[0]+20))(XZ.get((s_[4],s_[6],s_[8],s_[7]),[0,0])))
# what was known about each player and team before the match
PL={};TM={};pre={}
for k,x in enumerate(H):
    r={};tr_=[]
    for t in(0,1):
        for s_ in x['s']:
            if s_[0]==t and s_[9] and (t,s_[9]) not in r:
                v=PL.get((x['t'][t],s_[9]),[0,0.,0]);r[t,s_[9]]=(v[1]/(v[2]+4),(v[0]>0)*v[2])
        v=TM.get(x['t'][t],{'R':[0,0.],'L':[0,0.]});tr_.append({q:v[q][1]/(v[q][0]+60) for q in'RL'})
    pre[k]=(r,tr_)
    for t in(0,1):
        got={}
        for s_ in x['s']:
            if s_[0]!=t:continue
            if s_[9]:got.setdefault(s_[9],0.);got[s_[9]]+=xq(s_)*.6+s_[3]*.4
            if s_[5]!='C':
                v=TM.setdefault(x['t'][t],{'R':[0,0.],'L':[0,0.]})[s_[5]];v[0]+=1;v[1]+=s_[3]-xq(s_)
        for n_,q in got.items():v=PL.setdefault((x['t'][t],n_),[0,0.,0]);v[0]+=1;v[1]+=q;v[2]+=1
F_=['xq15','xqall','through15','fast15','six15','cross15','corner15','set15','side15','right15','left15','bestside15','star15','starall','xq15o','xqallo','fast15o','through15o'];X2={k:np.zeros(N_) for k in F_};has=np.zeros(N_,bool);by={}
for r in range(N_):by.setdefault(g[r],[]).append(r)
for q,rows in by.items():
    k=mp[q]
    if k is None:continue
    x=H[k];pr_,ts=pre[k];S2=[[(s_,xq(s_),pr_.get((t,s_[9]),(0,0))[0]) for s_ in x['s'] if s_[0]==t] for t in(0,1)]
    for r in rows:
        has[r]=True;hh=2 if h[r]>2 else 1;M=m[r];t=int(i[r])
        for tt_,o_ in((t,''),(1-t,'o')):
            al=[z for z in S2[tt_] if z[0][1]<hh or z[0][1]==hh and z[0][2]<=M];re_=[z for z in al if z[0][1]==hh and z[0][2]>M-15 or hh==2 and z[0][1]==1 and M<60 and z[0][2]>M-15]
            X2['xq15'+o_][r]=sum(z[1] for z in re_);X2['xqall'+o_][r]=sum(z[1] for z in al);X2['fast15'+o_][r]=sum(z[0][7]=='fast' for z in re_);X2['through15'+o_][r]=sum(z[0][6]=='through' for z in re_)
            if o_:continue
            for n_,f_ in(('six15',lambda s_:s_[4]=='six'),('cross15',lambda s_:s_[6]=='cross'),('corner15',lambda s_:s_[7]=='corner'),('set15',lambda s_:s_[7] in('setpiece','freekick')),('side15',lambda s_:s_[5]!='C'),('right15',lambda s_:s_[5]=='R'),('left15',lambda s_:s_[5]=='L')):X2[n_][r]=sum(f_(z[0]) for z in re_)
            X2['bestside15'][r]=sum(ts[t][z[0][5]] for z in re_ if z[0][5]!='C')
            X2['star15'][r]=sum({z[0][9]:z[2] for z in re_}.values());X2['starall'][r]=sum({z[0][9]:z[2] for z in al}.values())
# only minutes where the last 15 minutes are inside the same half
ok=has&((h<2)&(m>=15)&(m<=45)|(h>2)&(m<=80));print('rows',ok.sum(),'new',(ok&te).sum())
def tab(n,k):
    a_=[]
    for T in(~te,te):
        z=k&ok&T;a_.append(f'n {z.sum():6} model {p[z].mean()*100:.1f} came {y[z].mean()*100:.1f}±{196*(y[z].mean()*(1-y[z].mean())/z.sum())**.5:.1f}')
    print(f'{n:44} old {a_[0]} | NEW {a_[1]}')
def fit(F,Y_,off,tr,ev,l=5.):
    X_=np.column_stack([np.ones(N_)]+F);mu=X_[tr].mean(0);sd=X_[tr].std(0)+1e-9;mu[0]=0;sd[0]=1;X_=(X_-mu)/sd;w=np.zeros(X_.shape[1]);A1=X_[tr];t=Y_[tr];o=off[tr]
    for _ in range(8):
        u=1/(1+np.exp(-(A1@w+o)));w+=np.linalg.solve(A1.T@(A1*(u*(1-u))[:,None])+l*np.eye(len(w)),A1.T@(t-u)-l*w)
    return 1/(1+np.exp(-(X_@w+off))),w
off=np.log(p/(1-p));ll=lambda u,z:-(y[z]*np.log(u[z])+(1-y[z])*np.log(1-u[z]))
def auc(u,z):
    r=np.argsort(np.argsort(u[z]))+1;t=y[z]==1;return (r[t].sum()-t.sum()*(t.sum()+1)/2)/(t.sum()*(~t).sum())
tr,ev=ok&~te,ok&te;b0,_=fit([],y,off,tr,ev);L0=ll(b0,ev);print('--- model + extra, tested on NEW: base logloss %.5f auc %.4f'%(L0.mean(),auc(b0,ev)));gs=g[ev];ug,ix=np.unique(gs,return_inverse=True)

v=X2;L=np.log
sets={'better chance values':[v['xq15']-c('xg15'),v['xqall'],v['xq15'],v['xq15o'],v['xqallo']],'attack types last 15':[v[k] for k in('through15','fast15','six15','cross15','corner15','set15','through15o','fast15o')],'side: right / left':[v['right15'],v['left15']],"team's better side":[v['bestside15']],'dangerous players shot (15)':[v['star15']],'dangerous players shot (match)':[v['star15'],v['starall']]}
sets['ALL together']=[x for F in sets.values() for x in F]
for n,F in sets.items():
    u,w=fit(F,y,off,tr,ev);dd=L0-ll(u,ev);cc=np.bincount(ix,dd);print(f'{n:32} gain x1e5 {dd.mean()*1e5:6.1f} ±{196e3*cc.std()*len(cc)**.5/len(dd):.1f} auc {auc(u,ev):.4f} mean move {np.abs(u-b0)[ev].mean()*100:.2f} pts',np.round(w[1:],3)[:8])
print('--- raw: next 15 min, model against reality')
for n,k in(('fast break in last 15',v['fast15']>0),('through ball in last 15',v['through15']>0),('chance in six-yard box',v['six15']>0),('2+ from crosses',v['cross15']>=2),('2+ after corners',v['corner15']>=2),('2+ from the right',v['right15']>=2),('2+ from the left',v['left15']>=2),('dangerous players shot, top 10%',v['star15']>=np.quantile(v['star15'][ok],.9)),('dangerous players in match, top 10%',v['starall']>=np.quantile(v['starall'][ok],.9))):
    print(f'{n:38}',' | NEW '.join(f'n {(k&T).sum():6} model {p[k&T].mean()*100:.1f} came {y[k&T].mean()*100:.1f}±{196*(y[k&T].mean()*(1-y[k&T].mean())/(k&T).sum())**.5:.1f}' for T in(tr,ev)))
np.savez('t7.npz',has=has,**v)
