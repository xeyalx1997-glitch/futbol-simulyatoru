// Matches outside ESPN's list: finds each one on SportScore (public widget API) so the page can follow it live.
// Rates come from dunya-model.json (pipeline/yeni.py). A team is looked up by name, then confirmed by its own schedule:
// the same kick-off time and a similar opponent. Known teams are remembered in dunya-teams.json.
import{readFileSync,writeFileSync,existsSync}from'node:fs';import{execFile}from'node:child_process';import{like,sound}from'./misli.mjs';
const B='https://sportscore.com/api/widget/',LG='the-botola-pro egyptian-premier-league egyptian-division-2 united-arab-emirates-adnoc-pro-league tunisian-professional-league-1 iran-pro-league thai-league-1 jordan-premier-league saudi-professional-league saudi-arabia-division-1 iraq-stars-league bahrain-premier-league israel-premier-league turkish-super-league indonesian-super-league kuwaiti-premier-league israel-leumit-league algerian-ligue-professionnelle-1'.split(' ');
const get=u=>new Promise(ok=>execFile('curl',['-sf','--compressed','-m','20',B+u],{maxBuffer:3e7},(e,o)=>{try{ok(e?null:JSON.parse(o))}catch{ok(null)}}));
const read=(f,d)=>existsSync(f)?JSON.parse(readFileSync(f,'utf8')):d,bare=s=>s.replace(/^(al|əl|el)[- ]/i,'').replace(/ \((w|q)\)$/i,' women');
// a shared long word also counts: "Al-Ittihad" is "Ittihad Alexandria SC" (only used together with the same kick-off and the other team)
const plain=s=>s.replace(/ş/g,'s').replace(/Ş/g,'S'),words=s=>bare(s).split(/[\s().'-]+/).filter(w=>w.length>4),near=(a,b)=>Math.max(like(a,[b]),like(bare(a),[bare(b)]),like(plain(a),[plain(b)]),words(a).some(x=>words(b).some(y=>sound(x).length>1&&sound(x)===sound(y)))?.7:0),slug=u=>u.split('/').filter(Boolean).at(-2);
export async function dunya(left){const M=read('dunya-model.json',{m:{}}).m,ids=read('dunya-teams.json',{}),old=read('dunya.json',{m:[]}).m,now=Date.now(),free=new Set(left.map(e=>e.d+'|'+e.h+'|'+e.a));
 const keep=old.filter(x=>Date.parse(x.d)>now-3*864e5),have=new Set(keep.map(x=>x.id));
 const E=Object.entries(M).map(([id,x])=>({id,...x,t:Date.parse(x.d)})).filter(x=>!have.has(x.id)&&x.t>now-3*36e5&&x.t<now+40*36e5&&(free.has(x.t+'|'+x.n[0]+'|'+x.n[1])||x.t<now));
 if(!E.length)return{all:0,found:0,miss:[]};
 const day=(await get('matches/?sport=football&limit=50'))?.matches||[],pool=[];for(let i=0;i<LG.length;i+=4)(await Promise.all(LG.slice(i,i+4).map(l=>get('standings/?sport=football&slug='+l)))).forEach(d=>(d?.tables||[]).forEach(t=>t.rows.forEach(r=>pool.push([r.team,r.team_slug]))));
 const cache={},sched=async s=>cache[s]??=(await get('team/?sport=football&slug='+s))?.matches||[],miss=[];let found=0;
 const save=(x,m)=>{ids[x.n[0]]=m.home_slug||ids[x.n[0]];ids[x.n[1]]=m.away_slug||ids[x.n[1]];keep.push({id:x.id,s:slug(m.url),d:x.d,h:m.home,a:m.away,l:m.competition||'',r:x.r});found++};
 for(const x of E){const at=m=>Math.abs(Date.parse(m.time)-x.t)<=3e5,best=L=>L.filter(at).map(m=>({m,n:[near(x.n[0],m.home),near(x.n[1],m.away)]})).filter(q=>Math.min(...q.n)>=.5&&q.n[0]+q.n[1]>=1.2).sort((a,b)=>b.n[0]+b.n[1]-a.n[0]-a.n[1])[0]?.m;
  let m=best(day);if(!m)for(const i of[0,1]){const c=[...(ids[x.n[i]]?[ids[x.n[i]]]:[]),...pool.map(p=>[near(x.n[i],p[0]),p[1]]).filter(p=>p[0]>=.6).sort((a,b)=>b[0]-a[0]).slice(0,3).map(p=>p[1])];
   for(const s of c){const q=(await sched(s)).filter(at)[0];if(!q)continue;const me=ids[x.n[i]]===s||near(x.n[i],i?q.away:q.home)>=.65,op=near(x.n[1-i],i?q.home:q.away);if(me&&op>=.6){m=q;break}}if(m)break}
  if(m&&!keep.some(k=>k.s===slug(m.url)))save(x,m);else miss.push(x.n.join(' - ')+' '+x.d)}
 keep.sort((a,b)=>a.d.localeCompare(b.d));writeFileSync('dunya-teams.json',JSON.stringify(ids));writeFileSync('dunya.json',JSON.stringify({at:new Date().toISOString(),m:keep}));return{all:E.length,found,miss,keep}}
