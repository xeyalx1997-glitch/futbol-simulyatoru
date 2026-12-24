/* Live feed. Reads ESPN's public scoreboard from the viewer's browser and keeps the live panel up to date without typing. */
{
const API='https://site.api.espn.com/apis/site/v2/sports/soccer/',$=i=>document.getElementById(i);
let A,ID={},games=[],busy=false,okAt=0,watch=null,fresh=false,XI={};
const get=async u=>{const c=new AbortController,t=setTimeout(()=>c.abort(),12000);try{const r=await fetch(API+u,{signal:c.signal});if(!r.ok)throw Error(r.status);return await r.json()}finally{clearTimeout(t)}};
const day=h=>new Date(Date.now()+h*36e5).toLocaleDateString('en-CA',{timeZone:'America/New_York'}).replaceAll('-','');
const mins=s=>{const m=/(\d+)(?:'?\+(\d+))?/.exec(s||'');return m?Math.max(0,+m[1]-.5+(+m[2]||0)):0};
const phase=s=>s.type.state==='pre'?0:s.type.state==='post'?4:/HALFTIME/.test(s.type.name)?2:s.period>=2?3:1;
const dead=s=>/POSTPONED|CANCEL|ABANDON|SUSPEND/.test(s.type.name);
const team=t=>{const k=ID[t.id];if(k)return A.find(k[0],k[1]);const q=A.T.filter(x=>x.t===t.displayName&&x.l!=='INT');return q.length===1?q[0]:null};
function key(H,B,slug){if(!H||!B)return null;return H.l===B.l&&!/champions-league|europa-league|conference-league|uefa/.test(slug)?[H.l,H.t,B.t]:H.k&&B.k?['EUR',''+A.T.indexOf(H),''+A.T.indexOf(B)]:null}
function read(e){const c=e.competitions[0],h=c.competitors.find(t=>t.homeAway==='home'),a=c.competitors.find(t=>t.homeAway==='away'),slug=e.season?.slug||'';let H=team(h.team),B=team(a.team),k=key(H,B,slug);
 if(!k&&!/women|under|u-?\d\d|youth|club/i.test(slug+e.name)){const n=[h,a].map(t=>A.T.find(q=>q.l==='INT'&&q.t===t.team.displayName));if(n[0]&&n[1]){[H,B]=n;k=['INT',H.t,B.t]}}
 if(!k||dead(e.status))return null;
 const p=phase(e.status),m=p===2?45:p===4?90:p===0?0:mins(e.status.displayClock),ids=[h.team.id,a.team.id],goals=[+h.score||0,+a.score||0],ev=[];
 (c.details||[]).forEach(d=>{const i=ids.indexOf(d.team?.id);if(i<0||d.shootout)return;const mm=mins(d.clock?.displayValue),hh=/^4[5]'\+/.test(d.clock?.displayValue||'')||mm<45?1:3,base={h:hh,m:mm,i};if(d.scoringPlay)ev.push({...base,k:'g',own:d.ownGoal});else if(d.redCard)ev.push({...base,k:'r'})});
 if(p===0&&k[0]!=='INT'&&c.odds?.[0]&&learn(H,B,e.date,c.odds[0]))fresh=true;
 fixGoals(ev,goals,p,m);const st=t=>Object.fromEntries((t.statistics||[]).map(s=>[s.name,+s.displayValue]));
 return{id:e.id,k,x:/AET|PEN/.test(e.status.type.name),fr:/friendly/.test(slug),H,B,p,m,goals,ev,date:e.date,ids,names:[h.team.displayName,a.team.displayName],st:[st(h),st(a)],clock:e.status.displayClock}}
/* the score is the truth: move own goals to the side they counted for, then add or drop until it agrees */
function fixGoals(ev,goals,p,m){const n=i=>ev.filter(e=>e.k==='g'&&e.i===i).length;for(const e of ev)if(e.own&&n(e.i)>goals[e.i]&&n(1-e.i)<goals[1-e.i])e.i=1-e.i;
 [0,1].forEach(i=>{while(n(i)>goals[i])ev.splice(ev.findLastIndex(e=>e.k==='g'&&e.i===i),1);while(n(i)<goals[i])ev.push({h:p===4?3:p===2?1:p,m:p===2?45:m,i,k:'g'})});ev.sort((a,b)=>a.h-b.h||a.m-b.m)}
/* bookmaker odds from the feed; only taken before kick-off, so in-play prices never replace them */
const dec=m=>{m=m==='EVEN'||m==='even'?100:+m;return m?+(m>0?1+m/100:1+100/-m).toFixed(3):null};
const tid=(H,B)=>H.l+'/'+H.t+'|'+B.l+'/'+B.t;
function price(o){if(!o)return null;const v=k=>o.moneyline?.[k]?.close?.odds??o[k==='draw'?'drawOdds':k+'TeamOdds']?.moneyLine,q=['home','draw','away'].map(k=>dec(v(k)));if(!q.every(x=>x>1))return null;
 const line=parseFloat(String(o.total?.over?.close?.line??o.overUnder??'').replace(/^o/,'')),a=dec(o.total?.over?.close?.odds??o.overOdds),b=dec(o.total?.under?.close?.odds??o.underOdds);return{o:q,u:line%1===.5&&a>1&&b>1?[line,a,b]:null}}
function learn(H,B,date,o){const p=price(o),k=tid(H,B);if(!p)return false;const old=JSON.stringify(A.BK[k]);A.BK[k]={...p,d:date};return JSON.stringify(A.BK[k])!==old}
const pre=g=>{const[l]=g.k,b=l==='INT'?null:A.bk(g.H,g.B),fx=A.FX().find(x=>x[0]===l&&A.ref(l,x[2])===g.H&&A.ref(l,x[3])===g.B),nt=A.S.nt,lg=A.S.lg;A.S.nt=0;const o=b?.o||fx?.[6],r=A.lu(A.mix(A.base(l,g.H,g.B,0),o,b?.u),g.H,g.B,o);A.S.nt=nt;return r};
/* goal chance of a shot by where it was taken, measured on 217,000 shots */
const chance=t=>{t=(t||'').toLowerCase();return/penalty|from the spot/.test(t)?.78:/six yard|very close range/.test(t)?.29:/cent(re|er) of the box/.test(t)?.137:/difficult angle/.test(t)?.079:/outside the box|yards|long range/.test(t)?.037:/side of the box/.test(t)?.062:.3};
const xg=(L,f)=>[0,1].map(i=>L.filter(z=>z.i===i&&f(z)).reduce((a,z)=>a+z.q,0));
const cache={},tot=g=>g.st.every(s=>s.totalShots!=null)&&g.st[0].totalShots+g.st[1].totalShots>0?g.st.map(s=>s.totalShots):null;
/* shots so far, plus the last 15 minutes when the feed lists shots by minute or this page has watched long enough */
function shots(g){if(g.p<1)return[];const c=cache[g.id]||{},T=tot(g),L=c.sh&&Date.now()-c.at<9e4?c.sh:null,n=L&&[0,1].map(i=>L.filter(z=>z.i===i).length),full=!!L?.length&&(!T||n[0]+n[1]>=.7*(T[0]+T[1]));if(!T&&!full)return[];
 const now=[0,1].map(i=>Math.max(T?T[i]:0,full?n[i]:0)),old=seen(g,now),rec=full?recent(L,g.p,g.m):old,X=full?xg(L,()=>true):null;return[0,1].map(i=>({h:g.p,m:g.m,i,k:'x',v:[now[i],rec?rec[i]:null,full?X[i]:null]}))}
const recent=(L,h,m)=>{if(h===1&&m<15)return null;const lo=m-15;return[0,1].map(i=>L.filter(z=>z.i===i&&z.m>lo&&(z.h===h&&z.m<=m||h>1&&z.h===1&&m<60)).length)};
function seen(g,now){const l=(cache[g.id]??={}).log??=[],z=l.at(-1);if(!z||g.m>z.m)l.push({m:g.m,n:now});const o=l.filter(q=>q.m<=g.m-14&&q.m>=g.m-19).at(-1);return o?now.map((v,i)=>Math.max(0,v-o.n[i])):null}
/* the same reading for every past minute, so the chart is complete even when the page was opened late */
function past(g){const L=cache[g.id]?.sh,out=[];if(!L?.length||L.length<.7*(tot(g)||[0]).reduce((a,b)=>a+b,0))return out;const at=(h,m)=>{const r=recent(L,h,m),X=xg(L,z=>z.h<h||z.h===h&&z.m<=m);[0,1].forEach(i=>out.push({h,m,i,k:'x',v:[L.filter(z=>z.i===i&&(z.h<h||z.h===h&&z.m<=m)).length,r&&r[i],X[i]]}))};
 for(let m=5;m<(g.p===1?g.m:46);m+=2.5)at(1,m);if(g.p>2)for(let m=46;m<g.m;m+=2.5)at(3,m);return out}
function odds(g){const p0=pre(g),{c,done,w,nx,soon}=A.rate(g.p,g.m,[...g.ev,...shots(g)],p0),q=g.p>0&&g.p<4?soon():null,hot=q?[0,1].filter(i=>q[i]>=A.HI).map(i=>[i,q[i]]):[];return{hot,st:g.p>0&&g.p<4?A.style(c,p0,done):null,w,nx}}
function list(){const E=A.esc,N=A.nm,live=g=>g.p>0&&g.p<4,r=[...games].sort((a,b)=>live(b)-live(a)||(a.p===4)-(b.p===4)||a.date.localeCompare(b.date));$('indi').hidden=!r.length;
 $('ili').innerHTML=r.map(g=>{const o=odds(g),t=new Date(g.date),c=g.p===0?String(t.getHours()).padStart(2,'0')+':'+String(t.getMinutes()).padStart(2,'0'):g.p===2?'Fasilə':g.p===4?'Bitdi':E(g.clock);
  const str=g.p===0&&!g.fr&&A.S.md==='mix'&&g.k[0]!=='INT'&&g.k[0]!=='EUR'&&Math.max(o.w[0],o.w[2])>=A.ST;return`<button class="fx${str?' str':''}" data-id="${E(g.id)}"><span class="d">${live(g)?`<b>${c}</b>`:c}</span><span>${E(N(g.H.t))} – ${E(N(g.B.t))}${str?A.TAG:''}${o.hot.map(([i,p])=>` <span class="tag">Qol siqnalı: ${E(N((i?g.B:g.H).t))} ${A.pc(p)}</span>`).join('')}<small>${g.fr?'Yoldaşlıq oyunu, proqnoz daha az etibarlıdır':E(A.lnm(g.k[0]))}</small></span><span class="bt">${g.p===4?'':`${E(N(g.H.t))} ${A.pc(o.w[0])}, heç-heçə ${A.pc(o.w[1])}, ${E(N(g.B.t))} ${A.pc(o.w[2])}<br><small>Növbəti qol: ${E(N(g.H.t))} ${A.pc(o.nx[0])}, qol olmur ${A.pc(o.nx[1])}, ${E(N(g.B.t))} ${A.pc(o.nx[2])}</small>${o.st?`<br><small>Temp ${o.st.tempo}. ${E(N(g.H.t))}: ${o.st.s[0].toLowerCase()}. ${E(N(g.B.t))}: ${o.st.s[1].toLowerCase()}</small>`:''}`}</span><span class="pc">${g.p?g.goals.join(':'):''}</span></button>`}).join('');
 const t=new Date(okAt);$('itx').textContent='Son yeniləmə: '+t.toLocaleTimeString('en-GB')+'. Hesablar avtomatik gəlir.'}
/* distance from the usual eleven: starts these players made in the team's last 10 league games against the most-used eleven */
function eleven(g,ro){if(g.k[0]==='INT'||g.k[0]==='EUR')return null;const z=g.ids.map(i=>{const x=(ro.find(r=>r.team?.id===i)?.roster||[]).filter(p=>p.starter).map(p=>p.athlete.id),h=XI[i];if(x.length!==11||!h||h[0]<6)return null;const c=h[1],best=Object.values(c).sort((a,b)=>b-a).slice(0,11).reduce((a,b)=>a+b,0);return{d:1-x.reduce((s,p)=>s+(c[p]||0),0)/best,out:Object.keys(c).filter(p=>c[p]>=.6*h[0]&&!x.includes(p)).length}});
 if(!z[0]||!z[1])return null;const k=tid(g.H,g.B),n={d:z[0].d-z[1].d,z};if(JSON.stringify(A.LU[k])!==JSON.stringify(n)){A.LU[k]=n;fresh=true}return n}
/* line-ups appear about an hour before kick-off: read them once for every listed game */
const got={};async function lineups(L=games){const q=L.filter(g=>g.p<4&&!A.LU[tid(g.H,g.B)]&&Date.parse(g.date)-Date.now()<48e5&&Date.now()-(got[g.id]||0)>3e5).slice(0,6);await Promise.allSettled(q.map(async g=>{got[g.id]=Date.now();const d=await get('all/summary?event='+g.id);eleven(g,d.rosters||[])}))}
async function detail(g){const d=await get('all/summary?event='+g.id),subs=[],sh=[];(d.commentary||[]).forEach(c=>{const p=c.play,i=g.names.indexOf(p?.team?.displayName);if(i<0||!/^(shot|goal|penalty---)/.test(p.type?.type))return;sh.push({i,q:chance(c.text),h:p.period?.number>1?3:1,m:mins(p.clock?.displayValue)})});Object.assign(cache[g.id]??={},{sh,at:Date.now()});
 (d.keyEvents||[]).filter(k=>k.type?.type==='substitution').forEach(k=>{const i=g.ids.indexOf(k.team?.id),[a,b]=(k.participants||[]).map(p=>p.athlete);if(i<0||!a)return;subs.push({h:k.period?.number>1?3:1,m:mins(k.clock?.displayValue),i,k:'n',txt:`${a.displayName} girdi${b?', '+b.displayName+' çıxdı':''}`})});
 if(g.k[0]!=='INT'&&d.pickcenter?.[0]&&(g.p===0||!A.bk(g.H,g.B))&&learn(g.H,g.B,g.date,d.pickcenter[0]))fresh=true;
 const ro=d.rosters||[],info=[0,1].map(i=>{const t=ro.find(r=>r.team?.id===g.ids[i]);return{f:t?.formation,x:(t?.roster||[]).filter(p=>p.starter).map(p=>p.athlete.displayName)}});return{subs,info,lu:eleven(g,ro)}}
function apply(g,x){A.put(v=>{const old=v.ev.filter(e=>e.k==='x'&&(e.h<g.p||e.h===g.p&&e.m<g.m)),line=past(g);
  Object.assign(v,{auto:true,h:g.p,b:g.m,t0:Date.now(),run:g.p===1||g.p===3,ev:[...g.ev,...(x?x.subs:v.ev.filter(e=>e.txt)),...(line.length?line:old),...shots(g)].sort((a,b)=>a.h-b.h||a.m-b.m)})});
 const X=shots(g).map(e=>e.v[2]),s=g.st,row=(n,k,u='')=>s[0][k]==null?'':`<span>${n}</span><span>${s[0][k]}${u}</span><span>${s[1][k]}${u}</span>`,N=[g.H,g.B].map(q=>A.nm(q.t));
 const lt=x?.lu?`<p>${x.lu.z.map((t,i)=>`${A.esc(N[i])}: adi heyətdən ${t.out?t.out+' oyunçu yoxdur':'hamı meydandadır'}`).join('. ')}. ${Math.abs(x.lu.d)<.03?'Faizə təsiri yoxdur':`Bu, ${A.esc(N[x.lu.d>0?1:0])} üçün üstünlükdür və faizə qatılıb`}.</p>`:'';
 $('lst').innerHTML=lt+(g.p?`<div class="stt"><span class="mut">Oyunun statistikası</span><span class="mut">Ev</span><span class="mut">Qonaq</span>${row('Topa sahiblik','possessionPct','%')+row('Zərbə','totalShots')+row('Dəqiq zərbə','shotsOnTarget')+(X[0]!=null?`<span>Qol şansı (xG)</span><span>${X[0].toFixed(1)}</span><span>${X[1].toFixed(1)}</span>`:'')+row('Künc','wonCorners')+row('Fol','foulsCommitted')}</div>`:'')+(x?x.info.map((t,i)=>t.x.length?`<p><b>${A.esc(N[i])}${t.f?', sxem '+A.esc(t.f):''}:</b> ${A.esc(t.x.join(', '))}</p>`:'').join(''):'');
}
/* put the newest odds into the open match unless the viewer typed their own */
function useOdds(){const g=cur(),b=g&&g.k[0]!=='INT'&&A.bk(g.H,g.B),S=A.S;if(!g||S.nt)return;if(!b){if(fresh)A.redo();return}const auto=!S.od.every(v=>+v>1)||S.od.join()===S.oa;if(auto){if(S.od.join()!==b.o.join()||fresh){S.od=[...b.o];S.oa=S.od.join();A.redo()}}else if(fresh)A.redo()}
const cur=()=>games.find(g=>g.k[0]===A.S.lg&&g.k[1]===String(A.S.h)&&g.k[2]===String(A.S.a));
async function follow(){const g=cur();document.body.classList.toggle('auto',!!g);$('lst').hidden=!g;if(!g){watch=null;$('las').textContent='';return}
 if(watch!==g.id){watch=g.id;$('lst').innerHTML=''}$('las').textContent='Bu oyun avtomatik izlənir, heç nə yazmaq lazım deyil.';let x=null;try{x=await detail(g)}catch{}if(cur()?.id===g.id)apply(g,x)}
async function poll(){if(busy||document.hidden)return;busy=true;try{const ds=[...new Set([day(0),day(9)])],r=await Promise.allSettled(ds.map(d=>get(`all/scoreboard?dates=${d}&limit=300`))),ok=r.filter(z=>z.status==='fulfilled');if(!ok.length)throw 0;
  const m=new Map;ok.flatMap(z=>z.value.events||[]).forEach(e=>{try{const g=read(e);if(g)m.set(g.id,g)}catch{}});games=[...m.values()];okAt=Date.now();useOdds();list();await lineups();await follow();useOdds();list();if(fresh){fresh=false;A.lists()}}
 catch{$('indi').hidden=false;if(!okAt)$('itx').textContent='Canlı mənbəyə qoşulmaq alınmadı, yenidən yoxlanılır. Aşağıda oyunu əl ilə qeyd edə bilərsən.';document.body.classList.remove('auto');if(okAt)$('itx').textContent='Canlı mənbəyə qoşulmaq alınmadı. Son məlumat: '+new Date(okAt).toLocaleTimeString('en-GB')+'. Yenidən yoxlanılır.'}finally{busy=false}}
let next=0;const loop=setInterval(()=>{if(!A||Date.now()<next)return;next=Date.now()+(games.some(g=>g.p>0&&g.p<4)?2e4:6e4);poll()},1000);
/* forecasts written before kick-off and how they ended */
async function diary(){let L=[];try{L=(await fetch('log.json').then(r=>r.ok?r.json():{})).m||[]}catch{}const E=A.esc,done=L.filter(x=>x.s).sort((a,b)=>b.d.localeCompare(a.d)),wait=L.length-done.length,last=done.slice(0,100),res=x=>x.s[0]>x.s[1]?0:x.s[0]===x.s[1]?1:2,best=x=>x.w.indexOf(Math.max(...x.w)),ok=x=>best(x)===res(x),n=last.length;
 if(!n){$('dt').textContent=wait?`${wait} oyunun proqnozu yazılıb, nəticələr gözlənilir.`:'Gündəlik təzə başlayıb. İlk nəticələr oyunlar bitəndən sonra görünəcək.';return}
 const hit=last.filter(ok).length,said=last.reduce((s,x)=>s+Math.max(...x.w),0)/n,T=done.filter(x=>x.t?.[1]>=.9),th=T.filter(x=>A.won(x.t[0],...x.s)).length;
 $('dn').innerHTML=[[`${hit} / ${n}`,'nəticəni düz tapıb'],[A.pc(said),'orta hesabla dediyi faiz'],...(T.length?[[`${th} / ${T.length}`,'90%+ proqnozlardan düz çıxan']]:[]),[wait,'nəticə gözləyir']].map(z=>`<div><b>${z[0]}</b>${z[1]}</div>`).join('');
 $('dt').textContent=(n<50?'Oyun sayı hələ azdır, bu rəqəmlərə görə nəticə çıxarmaq tezdir. ':'')+'Son oyunlar:';
 $('dl').innerHTML=last.slice(0,15).map(x=>{const b=best(x),h=A.nm(x.h),a=A.nm(x.a);return`<div class="note"><b>${ok(x)?'Düz':'Səhv'}</b> ${E(h)} – ${E(a)} ${x.s.join(':')}. Dediyi: ${E(b===1?'heç-heçə':(b?a:h)+' qalib')} ${A.pc(x.w[b])}${x.t?.[1]>=.9?`. ${E(A.label(x.t[0],h,a))} ${A.pc(x.t[1])}: ${A.won(x.t[0],...x.s)?'düz':'səhv'}`:''}</div>`}).join('')}
async function boot(){while(!window.MOS)await new Promise(r=>setTimeout(r,100));const m=await fetch('espn.json').then(r=>r.json());ID=m.teams;try{XI=await fetch('xi.json').then(r=>r.ok?r.json():{})}catch{}A=window.MOS;diary();
 /* used by scripts/log.mjs: today's games with the forecast the page itself would show */
 A.scan=async d=>{const G=((await get(`all/scoreboard?dates=${d}&limit=300`)).events||[]).flatMap(e=>{try{const g=read(e);return g?[g]:[]}catch{return[]}});for(let i=0;i<G.length;i+=6)await lineups(G.slice(i,i+6));return G.map(g=>{const m=A.mat(...pre(g)),b=g.k[0]!=='INT'&&A.bk(g.H,g.B);return{id:g.id,n:g.names,d:g.date,l:g.k[0],h:g.H.t,a:g.B.t,p:g.p,x:g.x,fr:g.fr,s:g.goals,w:A.wdl(m),t:A.top(m),b:!!b,lu:!!A.LU[tid(g.H,g.B)]}})};
 $('ili').onclick=e=>{const b=e.target.closest('.fx'),g=b&&games.find(z=>z.id===b.dataset.id);if(!g)return;A.open(...g.k);follow();$('canli').scrollIntoView()};
 ['lg','h','a'].forEach(i=>$(i).addEventListener('change',()=>setTimeout(follow,50)));['hi','fx'].forEach(i=>$(i).addEventListener('click',()=>setTimeout(follow,50)));document.addEventListener('visibilitychange',()=>{if(!document.hidden)next=0})}
boot()}
