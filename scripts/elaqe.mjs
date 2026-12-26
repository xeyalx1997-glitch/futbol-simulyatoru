// Watched connections: "when this and this holds, the match ends so more often than bookmakers say". Found in 56,746 matches of 2019-2026
// (analysis/elaqe_axtar.py), but a search among random results finds nearly as many, so they are on trial: written before kick-off to elaqe.json,
// judged afterwards, shown on the page beside the forecast. They change no percentage. The rules are frozen as of 26.12.2026.
import{readFileSync,writeFileSync,existsSync}from'node:fs';
const read=(f,d)=>existsSync(f)?JSON.parse(readFileSync(f,'utf8')):d,H=36e5;
// chances behind prices, the margin taken out with a power (as on the page)
export function fair(o){let a=.5,b=3;for(let i=0;i<40;i++){const k=(a+b)/2;o.reduce((s,v)=>s+v**-k,0)>1?a=k:b=k}const q=o.map(v=>v**-a),s=q.reduce((x,y)=>x+y);return q.map(v=>v/s)}
// x: match of the log; h, a: what elaqe-team.json knows of the clubs; op: the prices of a few days ago
export function rules(x,h,a,op){const K=[],w=x.w,wd=new Date(Date.parse(x.d)+H).getUTCDay();
 if(x.l==='I2'){if(w[2]>=.25&&w[2]<.4)K.push(['mid','x']);if(wd>1&&wd<5)K.push(['week','x']);if(h&&h.n>=6&&a?.n>=6&&h.mid&&h.nw)K.push(['new','x'])}
 if(x.l==='E1'&&h&&!h.gap&&h.n>=6&&h.last>0&&w[2]>=.25&&w[2]<.33)K.push(['e1','2']);
 if(a&&!a.gap&&!a.old&&a.n>=6&&a.sh-a.gd>=6&&a.gd<=0&&op&&w[2]-fair(op)[2]>=.02)K.push(['luck','2']);return K}
// a club's file lags a few days behind; the log fills in the last result. gap: a match in between has no score yet; old: its shots are not known yet
export function club(T,log,l,t,before){const v=T?.[l]?.[t];if(!v)return null;const c={n:v[2],mid:v[3],nw:v[4],last:v[1],gd:v[5],sh:v[6]};
 for(const x of log){const d=Date.parse(x.d);if(x.l!==l||x.h!==t&&x.a!==t||x.d.slice(0,10)<=v[0]||d>=before-6*H)continue;if(!x.s){c.gap=1;continue}c.gap=0;c.old=1;c.last=(x.s[0]-x.s[1])*(x.h===t?1:-1)}return c}
export function elaqe(E,log,now=Date.now()){const S=read('elaqe.json',{b:[]}),F=read('elaqe-team.json',{}),fresh=F.at&&now-Date.parse(F.at)<4*864e5,book=read('book.json',{m:{}}).m,FX=new Map(read('fixtures.json',[]).map(x=>[[x[0],x[2],x[3]].join('|'),x])),ML=new Map((E||[]).filter(e=>e.g).map(e=>[e.g.id,e])),L=new Map(log.map(x=>[x.id,x]));
 // until kick-off the list follows the latest prices; what stood at the last run before kick-off stays for good
 const old=new Map(S.b.map(x=>[x.id+x.k,x])),B=S.b.filter(x=>Date.parse(x.d)<=now||!L.has(x.id));let on=0;
 for(const x of log){const t=Date.parse(x.d);if(t<=now||x.wd||x.fr||!x.b||!x.w)continue;const fx=FX.get([x.l,x.h,x.a].join('|')),[h,a]=[x.h,x.a].map(c=>fresh?club(F.l,log,x.l,c,t):null);
  for(const[k,q]of rules(x,h,a,fx?.[6])){const i=q==='x'?1:2,bk=`${x.l}/${x.h}|${x.l}/${x.a}`,o=(book[bk]||book[bk+'#'])?.o?.[i]||fx?.[6]?.[i],m=ML.get(x.id)?.o?.[i]||old.get(x.id+k)?.m;B.push({id:x.id,d:x.d,l:x.l,h:x.h,a:x.a,k,q,p:x.w[i],...(o?{o}:{}),...(m?{m}:{})});on++}}
 let done=0;for(const x of B){if(x.s||x.no)continue;const s=L.get(x.id)?.s;if(s){x.s=s;done++}else if(Date.parse(x.d)<now-72*H)x.no=1}
 B.sort((a,b)=>a.d.localeCompare(b.d));writeFileSync('elaqe.json',JSON.stringify({at:new Date(now).toISOString(),b:B}));return`coming ${on} settled ${done} total ${B.length}${fresh?'':' CLUB FILE OLD'}`}
