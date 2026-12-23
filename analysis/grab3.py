import subprocess,json,os,time,concurrent.futures as cf
t0=time.time();os.makedirs('h3',exist_ok=True);ids=json.load(open('ids2.json'))
def one(a):
    f=f'h3/{a[0]}.json'
    if os.path.exists(f):return
    r=subprocess.run(['curl','-s','--compressed','-m','20','https://site.api.espn.com/apis/site/v2/sports/soccer/all/summary?event='+a[0]],capture_output=True)
    try:d=json.loads(r.stdout)
    except Exception:return
    o={}
    for t in d.get('rosters',[]):
        o[t['team']['id']]=[[p['athlete']['id'],p.get('position',{}).get('abbreviation'),int(bool(p.get('starter'))),int(bool(p.get('subbedIn'))),next((s.get('value',0) for s in p.get('stats',[]) if s.get('name')=='totalGoals'),0),next((s.get('value',0) for s in p.get('stats',[]) if s.get('name')=='goalAssists'),0)] for p in t.get('roster',[])]
    json.dump(o,open(f,'w'))
with cf.ThreadPoolExecutor(14) as p:list(p.map(one,ids))
print('done',len(os.listdir('h3')),round(time.time()-t0))
