# Which attacks score, is it a habit or luck, and does it help the live forecast? Needs huc/*.jsonl (shot texts of ESPN summaries). Result: big differences between kinds, but no gain in the live chance
import json,re,numpy as np,collections
def mm(s):
    x=re.findall(r'\d+',s or '');return (int(x[0])+(int(x[1]) if len(x)>1 else 0)) if x else None
def parse(k,t):
    t=t.lower().split('assisted by');b=t[0];a=t[1] if len(t)>1 else '';al=b+' '+a
    z='P' if k.startswith('penalty') or 'penalty' in b and 'converts' in b else 'six' if re.search('six yard|very close',b) else 'angle' if 'difficult angle' in b else 'centre' if re.search('cent(re|er) of the box',b) else 'side' if 'side of the box' in b else 'long' if re.search('long range|more than|yards',b) else 'out' if 'outside the box' in b else '?'
    m=re.search(r'(left|right) side of the|difficult angle(?: and long range)? on the (left|right)',b);s=(m.group(1) or m.group(2))[0].upper() if m else 'C'
    w='cross' if 'with a cross' in a else 'through' if 'through ball' in a else 'headpass' if 'headed pass' in a else 'pass' if a else 'alone'
    q='corner' if 'following a corner' in al else 'fast' if 'fast break' in al else 'setpiece' if 'set piece' in al else 'freekick' if 'free kick' in al else 'open'
    return z,s,w,q,'head' if 'header' in b else 'foot'
def load():
    o=[];seen=set()
    for p in(0,1,2):
        for l in open(f'huc/{p}.jsonl'):
            try:d=json.loads(l)
            except Exception:continue
            if d['i'] in seen:continue
            seen.add(d['i']);S=[]
            for k,i,h,c,a,t in d['s']:
                m=mm(c)
                if i<0 or h not in(1,2) or m is None or k.startswith('own'):continue
                S.append((i,h,m,int(k.startswith('goal') or 'scored' in k),*parse(k,t),a[0][1] if a else None,a[1][1] if len(a)>1 and 'ssisted by' in t else None))
            if len(S)>=5:o.append(dict(i=d['i'],d=d['d'],t=d['t'],n=d['n'],s=S))
    return sorted(o,key=lambda z:z['d'])
D=load();A=[(d['t'][s[0]],n,s) for n,d in enumerate(D) for s in d['s']];print('matches',len(D),'shots',len(A),'goals',sum(a[2][3] for a in A),D[0]['d'][:10],D[-1]['d'][:10])
def tab(nm,f,F=lambda s:True):
    c=collections.defaultdict(lambda:[0,0])
    for _,_,s in A:
        if F(s):c[f(s)][0]+=1;c[f(s)][1]+=s[3]
    print('--',nm);[print('  ',k,v[0],'goal %.1f%%'%(100*v[1]/v[0]),'of all goals %.0f%%'%(100*v[1]/sum(x[1] for x in c.values()))) for k,v in sorted(c.items(),key=lambda x:-x[1][1]/x[1][0]) if v[0]>200]
np_=lambda s:s[4]!='P'
tab('zone',lambda s:s[4]);tab('side',lambda s:s[5],np_);tab('side box only',lambda s:s[4]+' '+s[5],lambda s:s[4] in('side','angle','six'));tab('assist',lambda s:s[6],np_);tab('situation',lambda s:s[7],np_);tab('body',lambda s:s[8],np_);tab('centre by assist+body',lambda s:s[4]+' '+s[6]+' '+s[8],lambda s:s[4]=='centre');tab('centre by situation',lambda s:s[7]+' '+s[8],lambda s:s[4]=='centre')
XZ=collections.defaultdict(lambda:[0,0])
for _,_,s in A:k=(s[4],s[6],s[8],s[7]);XZ[k][0]+=1;XZ[k][1]+=s[3]
xg=lambda s:(XZ[s[4],s[6],s[8],s[7]][1]+2)/(XZ[s[4],s[6],s[8],s[7]][0]+20)
def rel(nm,key,val,F,mn):
    c=collections.defaultdict(lambda:[[],[]])
    for t,n,s in A:
        if F(s):
            k=key(t,s)
            if k:c[k][n%2].append(val(s))
    P=np.array([[np.mean(v[0]),np.mean(v[1]),len(v[0])+len(v[1])] for v in c.values() if min(len(v[0]),len(v[1]))>=mn])
    r=np.corrcoef(P[:,0],P[:,1])[0,1];print(f'{nm:52} n {len(P):4} avg shots {P[:,2].mean():.0f} repeat r={r:.2f} ±{1.96/len(P)**.5:.2f} spread sd {P[:,:2].std():.3f}')
print('-- does it repeat? half the matches against the other half (1 = habit, 0 = luck)')
T=lambda t,s:t;L=lambda s:s[5]!='C'
rel('team: share of side chances from the right',T,lambda s:s[5]=='R',L,20)
rel('team: share of shots from crosses',T,lambda s:s[6]=='cross',np_,40);rel('team: share from corners',T,lambda s:s[7]=='corner',np_,40);rel('team: share from fast breaks',T,lambda s:s[7]=='fast',np_,40)
rel('team: goals above chance, right side',T,lambda s:s[3]-xg(s),lambda s:s[5]=='R',15);rel('team: goals above chance, left side',T,lambda s:s[3]-xg(s),lambda s:s[5]=='L',15)
rel('team: goals above chance, crosses',T,lambda s:s[3]-xg(s),lambda s:s[6]=='cross',25);rel('team: goals above chance, all',T,lambda s:s[3]-xg(s),np_,40)
rel('player: chance quality per shot',lambda t,s:(t,s[9]) if s[9] else None,xg,np_,12);rel('player: goals above chance',lambda t,s:(t,s[9]) if s[9] else None,lambda s:s[3]-xg(s),np_,12)
