// The virtual budget: every day three coupons of 100 virtual manats each, written down before kick-off and never changed afterwards. No real money.
// Only "wins" and "does not lose"; Misli's total price of a coupon is at least 2. Of all pairs and triples the one with the highest chance is taken,
// then the next from other matches, so one result cannot sink two coupons. Written to budce.json, shown on the results page.
import{readFileSync,writeFileSync,existsSync}from'node:fs';
const H=36e5,STAKE=100,N=3,MIN=2,r4=x=>+x.toFixed(4),baku=t=>new Date(t+4*H).toISOString(),won=(q,[a,b])=>q==='1'?a>b:q==='2'?a<b:q==='1x'?a>=b:a<=b;
// choices of the matches still to start before 4 in the morning: at least the chance lo, not fallen by 5 points, no price that looks like a wrong pairing
export function choices(E,log,now,lo){const L=new Map(log.map(x=>[x.id,x])),day=baku(now-4*H).slice(0,10),out=[];
 for(const e of E||[]){const x=L.get(e.g?.id)||L.get('w'+e.id);if(!x?.w||!(x.b||x.o)||x.fr||x.s||e.d<now+6e5||baku(e.d-4*H).slice(0,10)!==day)continue;const[a,,b]=x.w,i=a>=b?0:1,p=[x.w[i*2],1-x.w[2-i*2]],o=[e.o?.[i*2],e.dc?.[i*2]],f=x.f&&[x.f[i*2],1-x.f[2-i*2]];
  ['12'[i],['1x','x2'][i]].forEach((q,k)=>{if(o[k]>=1.05&&p[k]>=lo&&p[k]*o[k]<1.06&&!(f&&f[k]-p[k]>=.045))out.push({id:x.id,d:x.d,h:x.h,a:x.a,l:x.l,...(x.wd?{wd:1}:{}),q,p:r4(p[k]),o:o[k],c:e.c||1})})}return out}
export function coupon(C){let best=null;const ok=(L,o,p)=>{if(o>=MIN-1e-9&&L.every(x=>x.c<=L.length)&&(!best||p>best.p))best={o:+o.toFixed(2),p:r4(p),L}};
 for(let i=0;i<C.length;i++)for(let j=i+1;j<C.length;j++){const a=C[i],b=C[j];if(a.id===b.id)continue;const o=a.o*b.o,p=a.p*b.p;ok([a,b],o,p);if(best&&p<=best.p)continue;for(let k=j+1;k<C.length;k++){const c=C[k];if(c.id!==a.id&&c.id!==b.id)ok([a,b,c],o*c.o,p*c.p)}}return best}
export function build(E,log,now){let K=[];for(const lo of[.645,.6]){let C=choices(E,log,now,lo);K=[];while(K.length<N){const b=coupon(C);if(!b)break;K.push(b);C=C.filter(x=>!b.L.some(y=>y.id===x.id))}if(K.length===N)break}
 return K.map(k=>({o:k.o,p:k.p,L:k.L.sort((a,b)=>a.d.localeCompare(b.d)).map(({c,...x})=>x)}))}
// a leg without a known 90-minute score three days later counts as price 1, as bookmakers do with a void match
export function settle(D,log,now){const L=new Map(log.map(x=>[x.id,x]));let n=0;for(const d of D)for(const k of d.k){if(k.r!=null)continue;for(const x of k.L){if(x.y!=null||x.no)continue;const l=L.get(x.id);if(l?.s){x.s=l.s;x.y=+won(x.q,l.s)}else if(Date.parse(x.d)<now-72*H)x.no=1}
  if(k.L.some(x=>x.y===0))k.r=0;else if(k.L.every(x=>x.y||x.no))k.r=+(STAKE*k.L.reduce((s,x)=>s*(x.no?1:x.o),1)).toFixed(2);if(k.r!=null)n++}return n}
export function budce(E,log,now=Date.now()){const S=existsSync('budce.json')?JSON.parse(readFileSync('budce.json','utf8')):{stake:STAKE,d:[]},day=baku(now-4*H).slice(0,10),h=+baku(now).slice(11,13);let made=0;
 // from 11 in the morning; when Misli's list is still short, the next run tries again, and from 17 on fewer than three are taken too
 if(E&&h>=11&&!S.d.some(d=>d.day===day)){const k=build(E,log,now);if(k.length===N||k.length&&h>=17){S.d.push({day,at:new Date(now).toISOString(),k});made=k.length}}
 const n=settle(S.d,log,now);writeFileSync('budce.json',JSON.stringify(S));return`days ${S.d.length} new ${made} settled ${n}`}
