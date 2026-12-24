// Keeps the last 10 starting line-ups of every team (xi-history.json) and the per-player start counts the page needs (xi.json).
// The same summaries feed the attack record of every team: hucum-history.json, and hucum.json for the page.
import{readFileSync,writeFileSync,existsSync}from'node:fs';import{execFile}from'node:child_process';import'../hucum.js';
const API='https://site.api.espn.com/apis/site/v2/sports/soccer/all/',days=+(process.argv[2]||4),budget=+(process.argv[3]||400)*1000,t0=Date.now();
const get=u=>new Promise(ok=>execFile('curl',['-sf','--compressed','-m','25',API+u],{maxBuffer:1e8},(e,o)=>{try{ok(JSON.parse(o))}catch{ok(null)}}));
const E=JSON.parse(readFileSync('espn.json','utf8')),ID=E.teams,LG=new Set(Object.entries(E.slug).filter(x=>!x[1].startsWith('uefa')).map(x=>x[0])),H=existsSync('xi-history.json')?JSON.parse(readFileSync('xi-history.json','utf8')):{seen:{},t:{}};
const pool=async(a,n,f)=>{let i=0;await Promise.all(Array.from({length:n},async()=>{while(i<a.length&&Date.now()-t0<budget)await f(a[i++])}))};
const ev=[];await pool(Array.from({length:days},(_,n)=>new Date(Date.now()-n*864e5).toISOString().slice(0,10).replaceAll('-','')),8,async d=>{for(const e of(await get(`scoreboard?dates=${d}&limit=400`))?.events||[])if(e.status.type.completed&&LG.has(/l:(\d+)/.exec(e.uid)?.[1])&&!H.seen[e.id]&&e.competitions[0].competitors.some(c=>ID[c.team.id]))ev.push([e.id,e.date])});
ev.sort((a,b)=>b[1].localeCompare(a[1]));let n=0;const HU=existsSync('hucum-history.json')?JSON.parse(readFileSync('hucum-history.json','utf8')):{},hu=[];
await pool(ev,12,async([id,date])=>{const s=await get('summary?event='+id);if(!s)return;H.seen[id]=date.slice(0,10);{const q=HUC.shots(s);if(q.out.length>=5)hu.push([date,q])}for(const r of s.rosters||[]){const t=r.team?.id,x=(r.roster||[]).filter(p=>p.starter).map(p=>+p.athlete.id);if(!ID[t]||x.length!==11)continue;(H.t[t]??=[]).push([date.slice(0,10),...x]);n++}});
const old=new Date(Date.now()-12*864e5).toISOString().slice(0,10);if(days<12)for(const k in H.seen)if(H.seen[k]<old)delete H.seen[k];
hu.sort((a,b)=>a[0].localeCompare(b[0])).forEach(([,q])=>q.ids.forEach((t,i)=>{if(ID[t])HU[t]=HUC.add(HU[t],q.out.filter(x=>x.i===i))}));writeFileSync('hucum-history.json',JSON.stringify(HU));writeFileSync('hucum.json',JSON.stringify(Object.fromEntries(Object.entries(HU).filter(x=>x[1].n>=5).map(([t,h])=>[t,HUC.brief(h)]))));
const out={};for(const t in H.t){H.t[t]=H.t[t].sort((a,b)=>a[0].localeCompare(b[0])).slice(-10);const c={};H.t[t].forEach(m=>m.slice(1).forEach(p=>c[p]=(c[p]||0)+1));out[t]=[H.t[t].length,c]}
writeFileSync('xi-history.json',JSON.stringify(H));writeFileSync('xi.json',JSON.stringify(out));
console.log(`HUCUM OK new ${hu.length} teams ${Object.keys(HU).length}`);console.log(`XI OK matches ${ev.length} line-ups ${n} teams ${Object.keys(out).length} with 6+ ${Object.values(out).filter(x=>x[0]>=6).length} ${Math.round((Date.now()-t0)/1000)}s`);
