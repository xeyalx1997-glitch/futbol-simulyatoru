// Runs the published page in Chrome, writes its forecasts before kick-off, fills in final scores, and saves current odds.
import{createServer}from'node:http';import{readFileSync,writeFileSync,existsSync}from'node:fs';import{execFile}from'node:child_process';import{createRequire}from'node:module';import{misli}from'./misli.mjs';import{dunya}from'./dunya.mjs';import{ST}from'./menbe.mjs';import{emsal}from'./emsal.mjs';import{budce}from'./budce.mjs';import{elaqe}from'./elaqe.mjs';
const{chromium}=createRequire(import.meta.url)(process.env.PW||'playwright-core'),read=(f,d)=>existsSync(f)?JSON.parse(readFileSync(f,'utf8')):d;
const types={html:'text/html',js:'text/javascript',json:'application/json'};
const srv=createServer((q,r)=>{const f=q.url==='/'?'index.html':q.url.slice(1).split('?')[0];if(!/^[\w-]+\.(html|js|json)$/.test(f)||!existsSync(f)){r.statusCode=404;return r.end()}r.setHeader('content-type',types[f.split('.').pop()]);r.end(readFileSync(f))}).listen(0);
await new Promise(r=>srv.on('listening',r));
const curl=u=>new Promise((ok,no)=>execFile('curl',['-sf','--compressed','-m','25',u],{maxBuffer:1e8},(e,o)=>e?no(e):ok(o)));
const b=await chromium.launch(process.env.PW?{}:{channel:'chrome'}),p=await b.newPage();p.on('pageerror',e=>console.log('page error',e.message));
await p.route(/site\.api\.espn\.com/,async r=>{try{await r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'application/json',body:await curl(r.request().url())})}catch{await r.abort()}});
await p.route(/sportscore\.com\/api\/widget/,async r=>{try{await r.fulfill({headers:{'access-control-allow-origin':'*'},contentType:'application/json',body:await curl(r.request().url())})}catch{await r.abort()}});
await p.goto(`http://localhost:${srv.address().port}/`);await p.waitForFunction(()=>window.MOS?.scan,null,{timeout:20000});
const day=n=>new Date(Date.now()+n*864e5).toLocaleDateString('en-CA',{timeZone:'America/New_York'}).replaceAll('-',''),log=read('log.json',{m:[]}),L=new Map(log.m.map(x=>[x.id,x])),now=Date.now();
let ok=0,settled=0,written=0;const soon=[],f=x=>+x.toFixed(4);
// f: chances of the first forecast that had bookmakers' prices behind it (home, draw, away, over 2.5), kept until kick-off so the page can say how they moved
const first=(o,d,g,has)=>o?.f&&Math.abs(Date.parse(o.d)-Date.parse(d))<432e5?{f:o.f}:has?{f:[...g.w,g.o2].map(f)}:{};
// bookmakers price the big leagues up to three weeks ahead, so odds are read that far
for(let n=-3;n<=20;n++){let G;try{G=await p.evaluate(d=>window.MOS.scan(d),day(n));ok++}catch(e){console.log('day',n,'failed');continue}
 for(const g of G){const o=L.get(g.id),t=Date.parse(g.d);if(g.p===0&&t>now&&n<=7)soon.push(g);
  if(g.p===0&&t>now&&t<now+30*36e5){L.set(g.id,{id:g.id,d:g.d,l:g.l,h:g.h,a:g.a,fr:g.fr?1:0,b:g.b?1:0,x:g.lu?1:0,w:g.w.map(f),t:[g.t[0],f(g.t[1])],r:g.r.map(f),...first(o,g.d,g,g.b),at:new Date(now).toISOString().slice(0,16)+'Z'});written++}
  else if(g.p===4&&o&&!o.s){if(!g.s)L.delete(g.id);else{o.s=g.s;if(g.x)o.et=1;settled++}}}}
// replay finished matches minute by minute and note the strong live alerts they gave
let replayed=0;for(let n=-3;n<=0;n++){const q=[...L.values()].filter(x=>x.s&&!x.sg&&!x.fr&&!x.et);if(!q.length)break;try{const R=await p.evaluate(([d,Q])=>window.MOS.sig(d,Q),[day(n),Object.fromEntries(q.map(x=>[x.id,x.r||null]))]);for(const id in R){L.get(id).sg=R[id];replayed++}}catch(e){console.log('signals',n,e.message.slice(0,100))}}
// the same for finished matches outside ESPN's list; wd marks them, they are left out of the forecast score
let world=0,wrote=0;try{const Wl=read('dunya.json',{m:[]}).m.filter(x=>!L.get('w'+x.id)?.s&&Date.parse(x.d)<now-105*6e4&&Date.parse(x.d)>now-3*864e5),R=await p.evaluate(ids=>window.MOS.wsig(ids),Wl.map(x=>x.id));for(const x of Wl)if(R[x.id]){L.set('w'+x.id,{...(L.get('w'+x.id)||{id:'w'+x.id,wd:1,d:x.d,l:x.l,h:x.h,a:x.a}),...R[x.id]});world++}}catch(e){console.log('world signals',e.message.slice(0,100))}
const book=await p.evaluate(()=>window.MOS.BK);if(!ok){console.log('RESULT FAILED: feed not reachable');process.exit(1)}
// Misli is optional: when its list cannot be read the last file stays, and the page hides prices older than a day
let r=null;try{r=await misli(soon);console.log(`MISLI OK list ${r.list} paired ${r.paired}`)}catch(e){console.log('MISLI FAILED',e.message.slice(0,120))}
try{const w=await dunya(r?.left);console.log('SOURCE',JSON.stringify(ST));console.log(`DUNYA OK new ${w.all} found ${w.found} with odds ${w.odds}`,w.miss.join('; ').slice(0,600))}catch(e){console.log('DUNYA FAILED',e.message.slice(0,120))}
// small leagues' forecasts come after their prices have been read, never from the prices of an hour ago
try{await p.evaluate(()=>window.MOS.renew());for(const x of await p.evaluate(()=>window.MOS.wscan())){const t=Date.parse(x.d);if(t>Date.now()&&t<now+30*36e5){L.set('w'+x.id,{id:'w'+x.id,wd:1,d:x.d,l:x.l,h:x.h,a:x.a,w:x.w.map(f),ow:x.ow.map(f),o:x.o,t:[x.t[0],f(x.t[1])],r:x.r.map(f),...first(L.get('w'+x.id),x.d,x,x.o),at:new Date(now).toISOString().slice(0,16)+'Z'});wrote++}}}catch(e){console.log('world forecasts',e.message.slice(0,100))}
await b.close();srv.close();
for(const k in book)if(Date.parse(book[k].d)<now-864e5)delete book[k];
// drop forecasts whose match never finished (postponed) after five days
const m=[...L.values()].filter(x=>x.s||Date.parse(x.d)>now-5*864e5).sort((a,b)=>a.d.localeCompare(b.d)).slice(-1500);
writeFileSync('log.json',JSON.stringify({m}));writeFileSync('book.json',JSON.stringify({at:new Date(now).toISOString(),m:book}));
console.log(`RESULT OK days ${ok} written ${written} settled ${settled} replayed ${replayed} world ${wrote}/${world} total ${m.length} with line-ups ${m.filter(x=>x.x).length} odds ${Object.keys(book).length}`);
// connections on trial (elaqe.json), they change no percentage
try{console.log('ELAQE OK',elaqe(r?.E,m))}catch(e){console.log('ELAQE FAILED',e.message.slice(0,200))}
// the free trial: Misli's prices against the other bookmakers' (emsal.json), it touches no forecast
try{const e=await emsal(r?.E,m);console.log('EMSAL OK',e)}catch(e){console.log('EMSAL FAILED',e.message.slice(0,200))}
// the virtual budget (budce.json): its choices come from the trial above, no real money, it touches no forecast
try{console.log('BUDCE OK',budce(read('emsal.json',{}).f,m))}catch(e){console.log('BUDCE FAILED',e.message.slice(0,200))}
if(r&&process.env.SHOW){for(const k in r.out)console.log(k,'=',r.out[k].n.join(' - '),r.out[k].o.join('/'));console.log('WEAK',r.weak);const D=new Set(soon.map(g=>Date.parse(g.d)));console.log('LEFT',r.left.filter(e=>D.has(e.d)).map(e=>e.h+' - '+e.a))}
