# (1) write the unseen test matches for siqnal.mjs; needs the h2/ match files that bt.py reads
import sys,json;sys.path.insert(0,'src')
from bt import load
D=[d for d in load() if d[0]>='2026-07-15']
q={'P':.78,'S':.29,'C':.137,'B':.062,'A':.079,'O':.037}
out=[]
for date,l,L,ev,go,sh,s,f in D:
    out.append(dict(L=[x*1.0 for x in L],s=s,g=[[e[1],e[2],e[3]] for e in go],x=[[e[1],e[2],e[3],q.get(e[4][:1],.3)] for e in sh],r=[[e[1],e[2],e[3]] for e in ev if e[0]=='red-card']))
json.dump(out,open('sig.json','w'));print(len(out))
