// A trial without money: does Misli ever pay more than a choice is worth? Worth = the middle of the other bookmakers' chances (SportScore,
// their margin taken out), read in the same run as Misli's price. One choice per match, the first time its price x chance reaches MIN.
// emsal.json: b the choices {q kind, o Misli's price, p chance then, n bookmakers, c [chance, Misli's price, time] at the last reading before kick-off, s 90-minute score}
//   f the same for the narrower rule of the virtual budget (budce.mjs): a side to win, chance STRONG or more, price x chance 1 or more
//   w matches still to come {f the nearest such choice, n choices compared, v best price x chance now, q its kind, o, p}, t day -> [matches, choices compared, best seen]. Nothing here enters the forecasts.
import{readFileSync,writeFileSync,existsSync}from'node:fs';import{like}from'./misli.mjs';import{get,ST}from'./menbe.mjs';
export const MIN=1.02,STRONG=.645;const H=36e5,read=(f,d)=>existsSync(f)?JSON.parse(readFileSync(f,'utf8')):d,r4=x=>+x.toFixed(4);
const each=async(L,f)=>{for(let i=0;i<L.length;i+=4)await Promise.all(L.slice(i,i+4).map(f))};
const mid=a=>{const v=[...a].sort((x,y)=>x-y),n=v.length;return n%2?v[n>>1]:(v[n/2-1]+v[n/2])/2};
// the margin is taken out with a power, more from long prices, the same way as on the page
export const fair=o=>{let a=.3,b=3;for(let n=0;n<50;n++){const k=(a+b)/2;o.reduce((s,v)=>s+v**-k,0)>1?a=k:b=k}return o.map(v=>v**-((a+b)/2))};
const slug=s=>s.toLowerCase().replace(/ø/g,'o').replace(/ß/g,'ss').replace(/ı/g,'i').replace(/ə/g,'e').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,''),part=(u,n)=>u.split('/').filter(Boolean).at(n);
const near=(a,L)=>Math.max(like(a,L),...L.map(b=>{const f=s=>slug(s).split('-').filter(w=>w.length>3),B=f(b);return f(a).some(w=>B.includes(w))?.8:0}));
// the other bookmakers' chance of every choice; a goal line needs three bookmakers on that very line, the result five
export function chances(markets){const R=(k,f)=>((markets||[]).find(q=>q.key===k)?.rows||[]).map(z=>f.map(c=>+z[c]||0)),w=R('1x2',['home','draw','away']).filter(r=>r.every(v=>v>1)),C={};let n=0;
 if(w.length>=5){n=w.length;const F=w.map(fair),q=[0,1,2].map(i=>mid(F.map(f=>f[i]))),t=q[0]+q[1]+q[2],[a,x,b]=q.map(v=>v/t);Object.assign(C,{1:a,x,2:b,'1x':a+x,12:a+b,x2:x+b})}
 const U={};for(const[l,o,u]of R('ou',['line','over','under']))if(l%1===.5&&o>0&&u>0)(U[l]??=[]).push(fair([1+o,1+u])[0]);for(const l in U)if(U[l].length>=3){const p=mid(U[l]);C['o'+l]=p;C['u'+l]=1-p}return{C,n}}
export function prices(all){const P={};for(const m of all){const o=[...m.o].sort((a,b)=>a.on-b.on).map(v=>v.od),k=m.t+'/'+m.st;if(k==='1/1'&&o.length===3)[P[1],P.x,P[2]]=o;else if(k==='2/92'&&o.length===3)[P['1x'],P[12],P.x2]=o;else if(k==='2/785'&&o.length===2&&+m.ov%1===.5)[P['u'+ +m.ov],P['o'+ +m.ov]]=o}return P}
// the best choice of a match. Far from the others on the result (0.12) means a wrong pairing or news they have not seen: not trusted
export function compare(all,markets){const P=prices(all),{C,n}=chances(markets);if(!C[1]||!P[1])return null;const f=fair([P[1],P.x,P[2]]);if(Math.max(Math.abs(f[0]-C[1]),Math.abs(f[1]-C.x),Math.abs(f[2]-C[2]))>.12)return{far:1};
 const L=Object.keys(C).filter(q=>P[q]>1).map(q=>({q,o:P[q],p:r4(C[q]),v:r4(P[q]*C[q])})).sort((a,b)=>b.v-a.v);return{n:L.length,bk:n,best:L[0],strong:L.find(x=>/^[12]$/.test(x.q)&&x.p>=STRONG)||null,C,P}}
// the 90-minute score; null when it is not known for sure (the same signs of extra time as in live.js)
export function final(r,l=''){if(r?.status!=='finished')return null;const s=[+r.home_score||0,+r.away_score||0],G=(r.incidents||[]).filter(e=>e.is_goal&&e.home_score!=null).map(e=>[e.time,e.home_score,e.away_score]).sort((a,b)=>a[0]-b[0]||a[1]+a[2]-b[1]-b[2]),tx=(r.status_text||'').toLowerCase(),cup=/cup|copa|coppa|kup|pokal|ta[cç]a|trophy|shield/i.test(l),late=(r.incidents||[]).some(e=>e.time>105);
 if(/postpon|cancel|abandon|interrupt|suspend/.test(tx))return{no:1};const sum=s[0]+s[1],top=Math.max(0,...G.map(q=>q[1]+q[2])),et=/extra|penalt|overtime/.test(tx)||late||(G.length||cup)&&sum>2+top;
 if(!et)return cup&&!G.length&&sum?{no:1}:{s};if(!late&&!G.length)return{no:1};const a=G.filter(q=>q[0]<=90).pop()||[0,0,0],q=a[1]===a[2]?a:G.find(q=>q[0]>90&&q[0]<=105&&q[1]===q[2])||a;return{s:[q[1],q[2]],et:1}}
export async function emsal(E,log){const{b=[],f=[],w={},t={}}=read("emsal.json",{}),S={b,f,w,t},T=read('emsal-teams.json',{k:{},s:{}}),now=Date.now(),K=new Map(read('dunya.json',{m:[]}).m.filter(x=>x.k).map(x=>[String(x.id),x])),L=new Map(log.map(x=>[x.id,x])),day=t=>new Date(t+4*H).toISOString().slice(0,10);let read_=0,far=[],lost=[],fresh=0,done=0;
 // Misli's list may be unreadable this hour: then only the finished matches are settled
 const V=(E||[]).filter(e=>e.d>now+3e5&&e.d<now+30*H),cache={},sched=s=>cache[s]??=get('team/?sport=football&slug='+s).then(d=>d?.matches||[]);
 await each(V,async e=>{const x=K.get(e.id);if(x){e.k=x.k;e.n=[x.h,x.a];e.l=x.l;return}const t=T.k[e.id];if(t?.k){e.k=t.k;e.n=t.n;e.l=t.l;return}if(t&&now-t.at<6*H)return;
  // the team's own schedule, found by its name, must have this kick-off and both names
  const N=e.g?[[e.g.h,e.g.n[0]],[e.g.a,e.g.n[1]]]:[[e.h],[e.a]];for(const i of[0,1])for(const s of new Set([T.s[slug(N[i][0])],...N[i].map(slug)].filter(Boolean))){const m=(await sched(s)).find(m=>Math.abs(Date.parse(m.time)-e.d)<=3e5&&near(m.home,N[0])>=.5&&near(m.away,N[1])>=.5);if(m){e.k=part(m.url,-1);e.n=e.g?[e.g.h,e.g.a]:[m.home,m.away];e.l=m.competition||'';T.k[e.id]={k:e.k,n:e.n,l:e.l,d:e.d};T.s[slug(N[0][0])]=m.home_slug;T.s[slug(N[1][0])]=m.away_slug;return}}
  T.k[e.id]={at:now,d:e.d};lost.push(e.h+' - '+e.a)});
 // every hour in the last three hours before kick-off, otherwise every three hours
 await each(V.filter(e=>e.k&&now-(S.w[e.id]?.at||0)>(e.d-now<3*H?1.5e6:1e7)),async e=>{const r=(await get('match/?sport=football&id='+e.k))?.match;if(!r||r.status&&r.status!=='upcoming'||Math.abs(Date.parse(r.time||e.d)-e.d)>3e5)return;const c=compare(e.all,r.odds?.markets);if(!c)return;if(c.far){far.push(e.h+' - '+e.a);return}if(!c.n)return;read_++;
  const g=S.w[e.id]||{d:e.d,h:e.n[0],a:e.n[1],l:e.l,m:0};S.w[e.id]={...g,at:now,n:Math.max(g.n||0,c.n),m:Math.max(g.m,c.best.v),...c.best,f:c.strong};
  let b=S.b.find(b=>b.id===e.id);if(!b&&c.best.v>=MIN){b={id:e.id,g:e.g?.id,k:e.k,d:e.d,h:e.n[0],a:e.n[1],l:e.l,q:c.best.q,o:c.best.o,p:c.best.p,n:c.bk,at:now};S.b.push(b);fresh++}
  const s=c.strong;let y=S.f.find(y=>y.id===e.id);if(!y&&s?.v>=1){y={id:e.id,g:e.g?.id,k:e.k,d:e.d,h:e.n[0],a:e.n[1],l:e.l,q:s.q,o:s.o,p:s.p,n:c.bk,at:now};S.f.push(y)}if(y&&c.C[y.q])y.c=[r4(c.C[y.q]),c.P[y.q]||null,now];
  if(b&&c.C[b.q])b.c=[r4(c.C[b.q]),c.P[b.q]||null,now]});
 for(const id in S.w){const x=S.w[id];if(x.d<=now){const t=S.t[day(x.d)]??=[0,0,0];t[0]++;t[1]+=x.n;t[2]=Math.max(t[2],x.m);delete S.w[id]}}
 await each([...S.b,...S.f].filter(b=>!b.s&&!b.no&&b.d<now-105*6e4),async b=>{const l=L.get(b.g)||L.get('w'+b.id);let f=l?.s?{s:l.s,et:l.et}:null;if(!f)f=final((await get('match/?sport=football&id='+b.k))?.match,b.l);if(f){Object.assign(b,f);done++}else if(b.d<now-5*24*H)b.no=1});
 for(const id in T.k)if(T.k[id].d<now)delete T.k[id];
 writeFileSync('emsal-teams.json',JSON.stringify(T));writeFileSync('emsal.json',JSON.stringify({at:new Date(now).toISOString(),ok:E?1:0,...S}));
 return`games ${V.length} known ${V.filter(e=>e.k).length} read ${read_} new ${fresh} strong ${S.f.length} settled ${done} | answers ${JSON.stringify(ST)} | far ${far.join('; ').slice(0,300)} | not found ${lost.join('; ').slice(0,400)}`}
