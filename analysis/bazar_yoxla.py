# Every past-record figure on the page for the rating from bookmakers' prices (pipeline/bazar.py) and for the score table, 38 leagues.
# Usage: python3 analysis/bazar_yoxla.py DIR [TARIX.json]   DIR: football-data.co.uk files E0_1920.csv ... E0_2627.csv, ARG.csv ...
#   TARIX: past cup matches (python3 pipeline/kubok.py --tarix 2019 2026 TARIX.json espn.json), the clubs' strength learns from them too, as on the site
# A match is forecast only from what was known 8 days earlier ("own": its prices are not out yet) or from its closing prices ("odds").
# Tuned on matches before July 2023; everything printed here is from July 2023 on.
import sys,os,glob,json,datetime as dt;sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','pipeline'))
import numpy as np;from bazar import *
GAP=int(os.environ.get('GAP',8));FROM=dt.date(2023,7,1);R=sorted(rows(sorted(glob.glob(sys.argv[1]+'/*.csv')),dt.date(1990,1,1)),key=lambda r:(r[0],r[1],r[2]))
T,G,Z={},{},{};F=[];p=u=0;q=Q;ROOT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');K_=sorted((k for k in cups(json.load(open(sys.argv[2])),json.load(open(ROOT+'/espn.json'))) if k[1] not in 'np'),key=lambda k:k[:4]) if len(sys.argv)>2 else []
def side(k,l,d):
    s=T.get(k)
    if s is None:return q['new'],q['nto'],0.
    a,b=s[0],s[1]
    if s[4]!=l:a=a*q['keep']+q['step']*(TIER.get(l,0)-TIER.get(s[4],0));b*=q['kto']
    elif d.toordinal()-s[5]>45:a*=q['reg'];b*=q['reg']
    return a,b,s[2]
for i,r in enumerate(R):
    if i==0 or r[0]!=R[i-1][0]:
        j=p
        while j<i and (r[0]-R[j][0]).days>=GAP:j+=1
        w=u
        while w<len(K_) and (r[0]-K_[w][0]).days>=GAP:w+=1
        run(R[p:j],T,G,K_[u:w],Z,{});p,u=j,w
    if r[0]<FROM or r[8] is None:continue
    m,h=G[r[1]][:2];c=CTRY.get(r[1],r[1])+'/';x,z=side(c+r[2],r[1],r[0]),side(c+r[3],r[1],r[0]);s=h+x[2]+x[0]-z[0];t=m+x[1]+z[1];F.append((i,math.exp((t+s)/2),math.exp((t-s)/2)))
ix=np.array([f[0] for f in F]);n=len(ix);H,A=(np.array([R[i][k] for i in ix],int) for k in(4,5));y=np.where(H>A,0,np.where(H==A,1,2));lg=np.array([R[i][1] for i in ix]);day=np.array([R[i][0].toordinal() for i in ix])
TB={}
for nm,u,v in(('own',np.array([f[1] for f in F]),np.array([f[2] for f in F])),('odds',np.exp([R[i][8] for i in ix]),np.exp([R[i][9] for i in ix]))):TB[nm]=np.concatenate([table(u[k:k+8000],v[k:k+8000]) for k in range(0,n,8000)])
FIVE=np.isin(lg,['E0','SP1','I1','D1','F1']);EU=np.isin(lg,['E0','E1','SP1','SP2','I1','I2','D1','D2','F1','F2','N1','P1','B1','T1','SC0','G1'])
MK={'1':lambda i,j:i>j,'2':lambda i,j:i<j,'1X':lambda i,j:i>=j,'X2':lambda i,j:i<=j,'12':lambda i,j:i!=j,'o1':lambda i,j:i+j>1,'u4':lambda i,j:i+j<5,'hs':lambda i,j:i>0,'as':lambda i,j:j>0,'h2':lambda i,j:i<3,'a2':lambda i,j:j<3}
r3=lambda v:round(float(v),3);ev={};HIST={}
for nm,M in TB.items():
    P_=wdl(M);mx=P_.max(1);hit=P_.argmax(1)==y;P2=1-np.minimum(P_[:,0],P_[:,2]);nl=np.where(P_[:,0]>=P_[:,2],y<2,y>0);b=mx>=.65;v=P2>=.8
    for t,z in(('all 38 leagues',np.ones(n,bool)),('16 main European leagues',EU),('five biggest leagues',FIVE)):
        print(f'{nm:4} {t:25} {z.sum():6} matches | right {hit[z].mean()*100:.1f} | 65%+ {(b&z).sum()}: said {mx[b&z].mean()*100:.1f} came {hit[b&z].mean()*100:.1f} | does not lose 80%+ {(v&z).sum()}: said {P2[v&z].mean()*100:.1f} came {nl[v&z].mean()*100:.1f}')
    rel=[]
    for lo,hi in((.33,.4),(.4,.45),(.45,.5),(.5,.55),(.55,.6),(.6,.65),(.65,.7),(.7,.75),(.75,.8),(.8,1)):k=(mx>=lo)&(mx<hi);rel.append([lo,hi,int(k.sum()),r3(mx[k].mean()),r3(hit[k].mean())])
    mk={}
    for k,f in MK.items():t=f(H,A);w=M[:,f(I,J)].sum(1);z=w>=.9;mk[k]=[int(z.sum()),r3(t[z].mean()) if z.any() else None,r3(w[z].mean()) if z.any() else None]
    top=np.argsort(-M.reshape(n,-1),1)[:,:3];s=mx>=.67;s&=P_.argmax(1)!=1
    ev[nm]=dict(rel=rel,mk=mk,n=n,acc=r3(hit.mean()),s3=r3((top==(np.minimum(H,10)*11+np.minimum(A,10))[:,None]).any(1).mean()),strong=[int(s.sum()),r3(hit[s].mean())],five=[int(FIVE.sum()),r3(hit[FIVE].mean())],nl=[int(v.sum()),r3(nl[v].mean())])
    # what came true when the page said 50-64, 65-79, 80+
    E=lambda *fs:(np.concatenate([M[:,f(I,J)].sum(1) for f in fs]),np.concatenate([f(H,A) for f in fs]));o={};S26={}
    for k,fs in dict(w=(MK['1'],MK['2']),nl=(MK['1X'],MK['X2']),o15=(MK['o1'],),o25=(lambda i,j:i+j>2,),b=(lambda i,j:(i>0)&(j>0),),t=(MK['hs'],MK['as']),u25=(lambda i,j:i+j<3,),u35=(lambda i,j:i+j<4,),o35=(lambda i,j:i+j>3,),x=(lambda i,j:i==j,)).items():
        a,c=E(*fs);yr=np.tile(day>=dt.date(2026,7,1).toordinal(),len(fs));B=lambda w:[(int(z.sum()),*(round(float(q[z].mean())*100,1) for q in(a,c))) if z.sum()>60 else None for lo,hi in((.495,.645),(.645,.795),(.795,1.01)) for z in[(a>=lo)&(a<hi)&w]];o[k]=B(yr|True);S26[k]=B(yr)
    HIST[nm]=o;
    for t,q in(('since July 2023',o),('this season only',S26)):print(f'     by kind [matches, said, came] at 50-64, 65-79, 80+, {t}: '+' | '.join(f'{k} {v}' for k,v in q.items()))
    for a in(.5,1.5,2.5,3.5,4.5):print(f'     over {a}: said {M[:,I+J>a].sum()/n*100:.1f} came {(H+A>a).mean()*100:.1f}',end='')
    print(f'\n     does not lose, by chance: '+', '.join(f'{lo:.2f}+ {k.sum()} said {P2[k].mean()*100:.1f} came {nl[k].mean()*100:.1f}' for lo,hi in((.8,.85),(.85,.9),(.9,1.01)) for k in[(P2>=lo)&(P2<hi)]))
    # four matches of one day's list on one slip
    g=np.random.default_rng(1);ra=[];su=[]
    for d in np.unique(day[v]):
        k=np.where(v&(day==d))[0]
        if len(k)>3:ra.append(nl[g.choice(k,4,False)].all());su.append(nl[k[np.argsort(-P2[k])][:4]].all())
    print(f'     four of a day, {len(ra)} days: random four all came {np.mean(ra)*100:.1f}%, the surest four {np.mean(su)*100:.1f}%')
if os.environ.get('SECIM'):import secim;secim.save(os.environ['SECIM'],league_own=(TB['own'],H,A),league_final=(TB['odds'],H,A))
if os.environ.get('NPZ'):np.savez(os.environ['NPZ'],k=np.array(['|'.join((R[i][0].isoformat(),R[i][1],R[i][2],R[i][3])) for i in ix]),H=H,A=A,**{q+'3':wdl(M) for q,M in TB.items()},**{q+'25':over(M) for q,M in TB.items()})
o=ev['own'];o.update(relo=ev['odds']['rel'],home=r3((y==0).mean()),modacc=o['acc'],bookacc=ev['odds']['acc'],oddacc=ev['odds']['acc'],s3o=ev['odds']['s3'],mko=ev['odds']['mk'],strong=dict(odds=ev['odds']['strong'],own=o['strong']),five=[o['five'][0],o['five'][1],ev['odds']['five'][1]],nl=[ev['odds']['nl'],o['nl']]);json.dump(o,open(os.environ.get('OUT','/dev/null'),'w'),separators=(',',':'));print(json.dumps(o))
