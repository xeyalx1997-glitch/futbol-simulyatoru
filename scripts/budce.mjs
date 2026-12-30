// The virtual budget: 100 virtual manats a choice, written down before kick-off and never changed afterwards. No real money.
// Since 31.12.2026: single matches only, a side to win with a chance of 65%+ and Misli's price at least as high as that chance is worth
// (emsal.mjs, list f). In 60,117 past matches one bookmaker's early prices like that gave 105 of 100 back (292 choices, +-6), at closing prices 102 (428, +-5): a hint, not a proof.
// The days before that hold coupons of two or three matches with a total price of 2; by their own chances they were worth 79 of 100.
import{readFileSync,writeFileSync,existsSync}from'node:fs';
const H=36e5,STAKE=100,baku=t=>new Date(t+4*H).toISOString(),won=(q,[a,b])=>q==='1'?a>b:q==='2'?a<b:q==='1x'?a>=b:a<=b;
// F: choices of emsal.json; one bet per match, on the day of the match (days start at 4 in the morning)
export function add(S,F,now){const have=new Set(S.d.flatMap(d=>d.s?d.k.map(k=>k.e):[]));let n=0;for(const x of F||[]){if(have.has(x.id)||x.d<=now||x.no)continue;const day=baku(x.d-4*H).slice(0,10);let d=S.d.find(d=>d.day===day&&d.s);if(!d)S.d.push(d={day,s:1,at:new Date(now).toISOString(),k:[]});
  d.k.push({e:x.id,o:x.o,p:x.p,L:[{id:x.g||'w'+x.id,d:new Date(x.d).toISOString().slice(0,16)+'Z',h:x.h,a:x.a,l:x.l,...(x.g?{}:{wd:1}),q:x.q,p:x.p,o:x.o}]});have.add(x.id);n++}S.d.sort((a,b)=>a.day.localeCompare(b.day)||(a.s||0)-(b.s||0));return n}
// a leg without a known 90-minute score counts as price 1, as bookmakers do with a void match: after three days, a single after five (emsal.mjs looks longer)
export function settle(D,log,F,now){const L=new Map(log.map(x=>[x.id,x])),M=new Map((F||[]).map(x=>[x.id,x]));let n=0;for(const d of D)for(const k of d.k){if(k.r!=null)continue;const f=k.e&&M.get(k.e);for(const x of k.L){if(x.y!=null||x.no)continue;const s=L.get(x.id)?.s||f?.s;if(s){x.s=s;x.y=+won(x.q,s)}else if(f?.no||Date.parse(x.d)<now-(k.e?120:72)*H)x.no=1}
  if(k.L.some(x=>x.y===0))k.r=0;else if(k.L.every(x=>x.y||x.no))k.r=+(STAKE*k.L.reduce((s,x)=>s*(x.no?1:x.o),1)).toFixed(2);if(k.r!=null)n++}return n}
export function budce(F,log,now=Date.now()){const S=existsSync('budce.json')?JSON.parse(readFileSync('budce.json','utf8')):{stake:STAKE,d:[]},made=add(S,F,now),n=settle(S.d,log,F,now);writeFileSync('budce.json',JSON.stringify(S));return`days ${S.d.length} new ${made} settled ${n}`}
