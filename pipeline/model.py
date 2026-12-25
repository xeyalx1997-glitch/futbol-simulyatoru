import csv,math,collections,datetime as dt,sys,os
import numpy as np
D=os.path.join(os.getcwd(),'data','')
def f(x):
    try:return float(x)
    except:return None
NEW={'ARG':'ARG','AUT':'AUT','BRA':'BRA','CHN':'CHN','DNK':'DEN','FIN':'FIN','IRL':'IRL','JPN':'JAP','MEX':'MEX','NOR':'NOR','POL':'POL','ROU':'ROM','RUS':'RUS','SWE':'SWE','SWZ':'SUI','USA':'USA'}
def iso(s):
    p=s.split('/');return f"{p[2] if len(p[2])==4 else '20'+p[2]}-{p[1]}-{p[0]}"
def xgs(x):   # xG where published, otherwise shots on target
    a,b=f(x.get('HxG')),f(x.get('AxG'))
    return (a/.31,b/.31) if a is not None and b is not None else (x.get('HST'),x.get('AST'))
# the sources changed the spelling of these clubs in mid-season; without this their history starts from zero under the new name
SAME={'MGladbach':"M'gladbach",'Nottm Forest':"Nott'm Forest",'Preussen Munster':'Preußen Münster','Din. Bucuresti':'Dinamo Bucuresti','U Craiova':'Univ. Craiova','Gornik Z.':'Gornik Zabrze','Ham-Kam':'HamKam','Colon Santa FE':'Colon Santa Fe'}
def load():
    R=[];last={}
    def add(d,lg,h,a,x,y,sh,sa,o):
        x,y=f(x),f(y)
        if x is None or y is None:return
        o=[f(v) for v in o];h,a=h.strip(),a.strip();R.append((dt.date.fromisoformat(d),lg,SAME.get(h,h),SAME.get(a,a),int(x),int(y),f(sh),f(sa),o if all(v and v>1 for v in o) else None))
    for x in csv.DictReader(open(D+'matches.csv')):
        lg=x['Division']
        if lg in NEW.values():continue
        last[lg]=max(last.get(lg,''),x['MatchDate']);add(x['MatchDate'],lg,x['HomeTeam'],x['AwayTeam'],x['FTHome'],x['FTAway'],x['HomeTarget'],x['AwayTarget'],[x[k] for k in('OddHome','OddDraw','OddAway')])
    for lg in last:
        for x in csv.DictReader(open(D+f'fd/{lg}.csv',encoding='utf-8-sig',errors='ignore')):
            if x['Date'] and iso(x['Date'])>last[lg]:add(iso(x['Date']),lg,x['HomeTeam'],x['AwayTeam'],x['FTHG'],x['FTAG'],*xgs(x),[x.get(k) for k in('AvgH','AvgD','AvgA')])
    for c,lg in NEW.items():
        for x in csv.DictReader(open(D+f'fd/{c}.csv',encoding='utf-8-sig',errors='ignore')):
            if x['Date']:add(iso(x['Date']),lg,x['Home'],x['Away'],x['HG'],x['AG'],None,None,[x.get(k) for k in('AvgCH','AvgCD','AvgCA')])
    # postponed games could appear under two dates: keep one per pair and day window
    R.sort(key=lambda r:(r[0],r[1],r[2]));return R
CTRY={'E0':'E','E1':'E','E2':'E','E3':'E','EC':'E','SC0':'S','SC1':'S','SC2':'S','SC3':'S','D1':'D','D2':'D','I1':'I','I2':'I','SP1':'P','SP2':'P','F1':'F','F2':'F'}
TIER={'E0':0,'E1':1,'E2':2,'E3':3,'EC':4,'SC0':0,'SC1':1,'SC2':2,'SC3':3,'D2':1,'I2':1,'SP2':1,'F2':1}
P=dict(k=.022,ks=.5,kh=.003,step=.22,keep=.7,reg=.97,kl=.001)
def run(R,p=P,venue=False):
    k,w=p['k'],p['ks'];T={};L={};out=[]
    for d,lg,h,a,gh,ga,sh,sa,od in R:
        l=L.setdefault(lg,[math.log(1.5),math.log(1.15),.32])
        c=CTRY.get(lg,lg);S=[]
        for t in(((h,'H'),(a,'A')) if venue else (h,a)):
            q=T.get((c,t))
            if q is None: q=T[(c,t)]=dict(a=-.1,d=-.1,h=0.,lg=lg,last=d,n=0,f=[]) if L[lg][-1] is not None and l[0]!=math.log(1.5) else dict(a=0.,d=0.,h=0.,lg=lg,last=d,n=0,f=[])
            if q['lg']!=lg:
                s=TIER.get(lg,0)-TIER.get(q['lg'],0)   # >0 relegated
                q['a']=q['a']*p['keep']+p['step']*s;q['d']=q['d']*p['keep']+p['step']*s;q['lg']=lg
            gap=(d-q['last']).days
            if gap>45:
                q['a']*=p['reg'];q['d']*=p['reg'];q['f']=[]
            S.append((q,gap))
        (H,gH),(A,gA)=S
        lh=math.exp(min(1.6,l[0]+H['a']-A['d']+H['h']));la=math.exp(min(1.6,l[1]+A['a']-H['d']-H['h']))
        out.append((lh,la,min(H['n'],A['n']),min(gH,14),min(gA,14),sum(H['f'][-5:])/5,sum(A['f'][-5:])/5,H['n'],A['n']))
        yh=gh if sh is None or sa is None else (1-w)*gh+w*sh*l[2]
        ya=ga if sh is None or sa is None else (1-w)*ga+w*sa*l[2]
        if sh is not None and sa is not None: l[2]+=.002*((gh+ga)-(sh+sa)*l[2])/9
        eh,ea=yh-lh,ya-la
        l[0]+=p['kl']*(gh-lh);l[1]+=p['kl']*(ga-la)
        for q in(H,A): q['kk']=k*(1+2.0*math.exp(-q['n']/8))
        H['a']+=H['kk']*eh;A['d']-=A['kk']*eh;A['a']+=A['kk']*ea;H['d']-=H['kk']*ea
        H['h']+=p['kh']*(eh-ea)-.01*H['h']
        for q,e,res in((H,(gh-ga)-(lh-la),(gh,ga,a,'E')),(A,(ga-gh)-(la-lh),(ga,gh,h,'S'))):
            q['f'].append(e);q.setdefault('m',[]).append((d.isoformat(),)+res);q['m']=q['m'][-10:];q['n']+=1;q['last']=d
    return out,T,L
K=np.arange(11);LF=np.array([math.lgamma(i+1) for i in K])
def probs(lh,la,rho):
    lh,la=np.asarray(lh)[:,None],np.asarray(la)[:,None]
    x=np.exp(K*np.log(lh)-lh-LF);y=np.exp(K*np.log(la)-la-LF);M=x[:,:,None]*y[:,None,:]
    lh,la=lh[:,0],la[:,0]
    M[:,0,0]*=1-lh*la*rho;M[:,0,1]*=1+lh*rho;M[:,1,0]*=1+la*rho;M[:,1,1]*=1-rho
    M/=M.sum((1,2),keepdims=True);i,j=np.indices((11,11))
    return np.stack([M[:,i>j].sum(1),M[:,i==j].sum(1),M[:,i<j].sum(1)],1),M[:,i+j>2].sum(1)
def ll(p,y):return -np.log(p[np.arange(len(y)),y]).mean()
