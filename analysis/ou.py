# does the bookmaker's over/under line improve total goals?
import sys;sys.path.insert(0,'src')
from model import *
import csv
R=load();out,_,_=run(R,venue=True);U={}
for x in csv.DictReader(open(D+'matches.csv')):
    a,b=f(x['Over25']),f(x['Under25'])
    if a and b and a>1 and b>1:U[(x['MatchDate'],x['HomeTeam'].strip(),x['AwayTeam'].strip())]=(1/a)/(1/a+1/b)
I=[i for i,r in enumerate(R) if r[0].year>=2023 and out[i][2]>=10 and (r[0].isoformat(),r[2],r[3]) in U]
O=np.array([out[i][:2] for i in I]);q=np.array([U[(R[i][0].isoformat(),R[i][2],R[i][3])] for i in I]);y=np.array([R[i][4]+R[i][5]>2 for i in I]);T=np.array([R[i][4]+R[i][5] for i in I])
p=probs(O[:,0],O[:,1],-.06)[1];L=lambda p:-np.where(y,np.log(p),np.log(1-p)).mean()
print(len(I),'model',L(p).round(5),((p>.5)==y).mean().round(4),'book',L(q).round(5),((q>.5)==y).mean().round(4));print([(w,L(w*p+(1-w)*q).round(5)) for w in(.1,.25,.4,.6)],p.mean(),q.mean(),y.mean())
