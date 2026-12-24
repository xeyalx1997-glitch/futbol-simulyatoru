// Collects what the live feed says about attacks, minute by minute, so it can be tested later: no use in the forecasts yet.
// Runs for MIN minutes, reads each live match of dunya.json every 3 minutes; one line per reading in yigim/DATE.jsonl:
// {i:id, p:status text, m:minute, s:[home,away], x:{label:[home,away]}} and, once finished, {i, fin:[h,a], g:[[minute, side, scorer]], r:[[minute, side]]}
import{readFileSync,appendFileSync,existsSync,readdirSync}from'node:fs';import{execFile}from'node:child_process';
const MIN=+(process.argv[2]||50),end=Date.now()+MIN*6e4,B='https://sportscore.com/api/widget/match/?sport=football&slug=',get=s=>new Promise(ok=>execFile('curl',['-sf','--compressed','-m','20',B+encodeURIComponent(s)],{maxBuffer:3e7},(e,o)=>{try{ok(e?null:JSON.parse(o).match)}catch{ok(null)}}));
const all=JSON.parse(readFileSync('dunya.json')).m,seen=new Set,last={},file=x=>`yigim/${x.d.slice(0,10)}.jsonl`;for(const f of readdirSync('yigim').filter(f=>f.endsWith('.jsonl')).slice(-4))for(const l of readFileSync('yigim/'+f,'utf8').split('\n'))if(l.includes('"fin"'))seen.add(JSON.parse(l).i);
const due=()=>all.filter(x=>{const t=Date.parse(x.d),n=Date.now();return!seen.has(x.id)&&t<n+6e4&&t>n-26*36e5&&(last[x.id]?.live!==false)});let n=0;
while(Date.now()<end){const L=due();for(let i=0;i<L.length;i+=3)await Promise.all(L.slice(i,i+3).map(async x=>{const r=await get(x.s);if(!r)return;const s=[+r.home_score||0,+r.away_score||0];
  if(r.status==='finished'){seen.add(x.id);n++;const I=r.incidents||[];return appendFileSync(file(x),JSON.stringify({i:x.id,fin:s,l:x.l,n:[x.h,x.a],r:x.r,g:I.filter(e=>e.is_goal).map(e=>[e.time,e.side==='home'?0:1,e.player||'',e.type]),c:I.filter(e=>/red/i.test(e.type||'')).map(e=>[e.time,e.side==='home'?0:1]),x:Object.fromEntries((r.stats||[]).map(q=>[q.label,[q.home,q.away]]))})+'\n')}
  if(r.status!=='live'){if(/postpon|cancel|abandon/i.test(r.status_text||r.status))last[x.id]={live:false};return}
  const X=Object.fromEntries((r.stats||[]).map(q=>[q.label,[q.home,q.away]])),k=JSON.stringify([r.live_minute,s,X]);if(last[x.id]?.k===k)return;last[x.id]={k};n++;appendFileSync(file(x),JSON.stringify({i:x.id,p:r.status_text,m:r.live_minute,s,x:X})+'\n')}));
 const soon=all.some(x=>{const t=Date.parse(x.d);return!seen.has(x.id)&&t<end&&t>Date.now()-3*36e5});if(!soon)break;await new Promise(r=>setTimeout(r,Math.min(18e4,Math.max(0,end-Date.now()))))}
console.log('YIGIM OK lines',n);
