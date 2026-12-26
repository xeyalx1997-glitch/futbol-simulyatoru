# What the watched connections (scripts/elaqe.mjs) need to know about every club of the 22 leagues, from its league matches of this season:
#   python3 elaqe.py OUT.json     after run.sh in the same folder
# club: [day of the last match, goal difference of that match, matches played, 1 = middle of the table, 1 = was not in this league last season,
#        goal difference of the last six matches, shots-on-target difference of the last six matches]
import csv,json,sys,glob,os,subprocess,io,datetime as dt
from model import SAME
S={}
for p in sorted(glob.glob('data/fd/*.csv')):
    l=os.path.basename(p)[:-4];G=[]
    for x in csv.DictReader(open(p,encoding='utf-8-sig',errors='ignore')):
        if 'Div' not in x:break
        try:a,b,c=x['Date'].split('/');d=dt.date(int(c)+(2000 if len(c)<3 else 0),int(b),int(a));g=int(x['FTHG']),int(x['FTAG'])
        except(ValueError,KeyError,TypeError,AttributeError):continue
        try:s=int(x['HST'])-int(x['AST'])
        except(ValueError,KeyError,TypeError):s=0
        G.append((d,*(SAME.get(x[k].strip(),x[k].strip()) for k in('HomeTeam','AwayTeam')),g[0]-g[1],s))
    if not G:continue
    old=set()
    if l=='I2':   # last season's clubs, for the rule about newcomers
        y=dt.date.today();y=y.year-(y.month<7);u=f'https://football-data.co.uk/mmz4281/{(y-1)%100:02d}{y%100:02d}/{l}.csv'
        t=subprocess.run(['curl','-sfL','-m','60','--retry','2',u],capture_output=True).stdout.decode('utf-8-sig','ignore')
        old={SAME.get(x[k].strip(),x[k].strip()) for x in csv.DictReader(io.StringIO(t)) for k in('HomeTeam','AwayTeam') if x.get(k)}
    T={}
    for d,h,a,g,s in sorted(G,key=lambda r:r[0]):T.setdefault(h,[]).append((d,g,s));T.setdefault(a,[]).append((d,-g,-s))
    rank=sorted(T,key=lambda t:(-sum(3*(g>0)+(g==0) for _,g,_ in T[t]),-sum(g for _,g,_ in T[t])));N=len(rank)
    S[l]={t:[str(M[-1][0]),M[-1][1],len(M),int(N*.35<rank.index(t)+1<=N*.7),int(len(old)>=16 and t not in old),sum(m[1] for m in M[-6:]),sum(m[2] for m in M[-6:])] for t,M in T.items()}
if len(S)<18:sys.exit(f'ELAQE PROBLEM only {len(S)} leagues')
json.dump({'at':dt.datetime.now(dt.timezone.utc).isoformat()[:16]+'Z','l':S},open(sys.argv[1],'w'),ensure_ascii=False,separators=(',',':'));print('ELAQE OK leagues',len(S),'new in I2',[t for t,v in S.get('I2',{}).items() if v[4]])
