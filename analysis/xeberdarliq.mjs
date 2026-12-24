// Which live alerts hold up when counted minute by minute at first showing? Needs all.json (siqnal.py export with events). Result: next goal 73% up to minute 80, 77% up to minute 60 (the page uses 60), result 90%+ 92% on unseen matches
import{readFileSync,writeFileSync}from'node:fs';import{isMainThread,Worker,workerData,parentPort}from'node:worker_threads';
const src=readFileSync('index.html','utf8'),a=src.indexOf('const HZ='),b=src.indexOf('function style(');
const{rate}=new Function('let PRE;'+src.slice(a,b)+';return{rate}')();
const RU={};for(const p of[.35])for(const g of[.5])for(const M of[60,80])RU[`A next goal p${p} gap${g} m${M}`]=(x)=>x.m<M&&[0,1].filter(i=>x.s[i]>=p&&x.gap*(i?-1:1)>=g).map(i=>['next',i]);
for(const p of[.8,.85,.9,.95])RU[`B result ${p}`]=x=>x.m<88&&[0,1,2].filter(k=>x.w[k]>=p).map(k=>['res',k]);
for(const p of[.85,.9,.95])RU[`B2 win only ${p}`]=x=>x.m<88&&[0,2].filter(k=>x.w[k]>=p).map(k=>['res',k]);
for(const p of[.75,.8,.85])RU[`C no more goals ${p}`]=x=>x.m<88&&x.none>=p?[['none',0]]:[];
for(const p of[.8,.85,.9])RU[`D team scores by end ${p}`]=x=>x.m<80&&[0,1].filter(i=>x.e[i]>=p).map(i=>['end',i]);
for(const p of[.85,.9,.95])RU[`E one more goal ${p}`]=x=>x.m<80&&1-x.none>=p?[['any',0]]:[];
if(isMainThread){const R=[];let k=4;for(let i=0;i<4;i++)new Worker(new URL(import.meta.url),{workerData:i}).on('message',x=>{R.push(...x);if(--k)return;
 for(const n in RU)for(const t of[0,1]){const q=R.filter(r=>r.n===n&&r.te===t);if(q.length<15)continue;const y=q.filter(r=>r.y).length/q.length,sd=q.reduce((s,r)=>s+r.p,0)/q.length,md=q.map(r=>r.m).sort((a,b)=>a-b)[q.length>>1];console.log(n.padEnd(28),t?'NEW':'old',String(q.length).padStart(5),'per match',(q.length/(t?1902:NO)).toFixed(2),'said',(sd*100).toFixed(0),'came',(y*100).toFixed(1),'±'+(196*Math.sqrt(y*(1-y)/q.length)).toFixed(1),'median min',md,n[0]==='A'?'15min '+(q.filter(r=>r.y15).length/q.length*100).toFixed(1)+' rival '+(q.filter(r=>r.rv).length/q.length*100).toFixed(1):'')}});
 const NO=Math.ceil(JSON.parse(readFileSync('all.json')).filter(d=>d.d<'2026-07-15').length/2)}
else{const all=JSON.parse(readFileSync('all.json')),te0=all.findIndex(d=>d.d>='2026-07-15'),D=all.filter((d,i)=>i>=te0||i%2===0).filter((_,i)=>i%4===workerData),out=[];
 for(const d of D){const te=d.d>='2026-07-15'?1:0,hv=e=>e[1]>1?3:1,ev=[...d.g.map(e=>({h:hv(e),m:e[2],i:e[0],k:'g'})),...d.r.map(e=>({h:hv(e),m:e[2],i:e[0],k:'r'}))],done=new Set,prev={};
  const T=[];for(let m=10;m<=45;m++)T.push([1,m]);for(let m=46;m<=88;m++)T.push([3,m]);
  for(const[h,m]of T){const H=h>1?2:1,bef=e=>e[1]<H||e[1]===H&&e[2]<=m,X=[0,1].map(i=>{const S=d.x.filter(e=>e[0]===i&&bef(e)),rc=h===1&&m<15?null:S.filter(e=>e[2]>m-15&&(e[1]===H||m<60)).length;return{h,m,i,k:'x',v:[S.length,rc,S.reduce((a,e)=>a+e[3],0)]}});
   const f=rate(h,m,[...ev,...X],d.L,30),x={m,w:f.w,none:f.nx[1],e:[1-f.no[0],1-f.no[1]],gap:(f.nx[0]-f.nx[2])/(f.nx[0]+f.nx[2]),s:Math.abs(f.nx[0]-f.nx[2])/(f.nx[0]+f.nx[2])>=.5&&m<80?f.soon():[0,0]};
   for(const n in RU)for(const[k,i]of RU[n](x)||[]){const id=n+k+i;if(done.has(id))continue;if(prev[id]!==m-1&&!(m===46&&prev[id]===45)){prev[id]=m;continue}done.add(id);
    const L=d.g.filter(e=>!bef(e)).sort((a,b)=>a[1]-b[1]||a[2]-b[2]),e2=h===1?(m+15<=47?[1,m+15]:[2,m+13]):[2,m+15];
    out.push({n,te,m,p:k==='next'?f.nx[i?2:0]:k==='res'?f.w[i]:k==='none'?x.none:k==='end'?x.e[i]:1-x.none,y:k==='next'?L[0]?.[0]===i:k==='res'?(d.s[0]>d.s[1]?0:d.s[0]===d.s[1]?1:2)===i:k==='none'?!L.length:k==='end'?L.some(e=>e[0]===i):L.length>0,rv:L.length>0&&L[0][0]!==i,y15:L.some(e=>e[0]===i&&(e[1]<e2[0]||e[1]===e2[0]&&e[2]<=e2[1]))})}}}
 parentPort.postMessage(out)}
