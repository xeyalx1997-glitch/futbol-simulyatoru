/* Live feed. Reads ESPN's public scoreboard from the viewer's browser and keeps the live panel up to date without typing. */
{
const API='https://site.api.espn.com/apis/site/v2/sports/soccer/',$=i=>document.getElementById(i);
let A,ID={},games=[],busy=false,okAt=0,watch=null;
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
 fixGoals(ev,goals,p,m);const st=t=>Object.fromEntries((t.statistics||[]).map(s=>[s.name,+s.displayValue]));
 return{id:e.id,k,fr:/friendly/.test(slug),H,B,p,m,goals,ev,date:e.date,ids,names:[h.team.displayName,a.team.displayName],st:[st(h),st(a)],clock:e.status.displayClock}}
/* the score is the truth: move own goals to the side they counted for, then add or drop until it agrees */
function fixGoals(ev,goals,p,m){const n=i=>ev.filter(e=>e.k==='g'&&e.i===i).length;for(const e of ev)if(e.own&&n(e.i)>goals[e.i]&&n(1-e.i)<goals[1-e.i])e.i=1-e.i;
 [0,1].forEach(i=>{while(n(i)>goals[i])ev.splice(ev.findLastIndex(e=>e.k==='g'&&e.i===i),1);while(n(i)<goals[i])ev.push({h:p===4?3:p===2?1:p,m:p===2?45:m,i,k:'g'})});ev.sort((a,b)=>a.h-b.h||a.m-b.m)}
const pre=g=>{const[l]=g.k,fx=A.FX().find(x=>x[0]===l&&A.ref(l,x[2])===g.H&&A.ref(l,x[3])===g.B),nt=A.S.nt,lg=A.S.lg;A.S.nt=0;const r=A.mix(A.base(l,g.H,g.B,0),fx?.[6]);A.S.nt=nt;return r};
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
function odds(g){const p0=pre(g),{c,done,w,nx}=A.rate(g.p,g.m,[...g.ev,...shots(g)],p0);return{st:g.p>0&&g.p<4?A.style(c,p0,done):null,w,nx}}
function list(){const E=A.esc,N=A.nm,live=g=>g.p>0&&g.p<4,r=[...games].sort((a,b)=>live(b)-live(a)||(a.p===4)-(b.p===4)||a.date.localeCompare(b.date));$('indi').hidden=!r.length;
 $('ili').innerHTML=r.map(g=>{const o=odds(g),t=new Date(g.date),c=g.p===0?String(t.getHours()).padStart(2,'0')+':'+String(t.getMinutes()).padStart(2,'0'):g.p===2?'Fasilə':g.p===4?'Bitdi':E(g.clock);
  return`<button class="fx" data-id="${E(g.id)}"><span class="d">${live(g)?`<b>${c}</b>`:c}</span><span>${E(N(g.H.t))} – ${E(N(g.B.t))}<small>${g.fr?'Yoldaşlıq oyunu, proqnoz daha az etibarlıdır':E(A.lnm(g.k[0]))}</small></span><span class="bt">${g.p===4?'':`${E(N(g.H.t))} ${A.pc(o.w[0])}, heç-heçə ${A.pc(o.w[1])}, ${E(N(g.B.t))} ${A.pc(o.w[2])}<br><small>Növbəti qol: ${E(N(g.H.t))} ${A.pc(o.nx[0])}, qol olmur ${A.pc(o.nx[1])}, ${E(N(g.B.t))} ${A.pc(o.nx[2])}</small>${o.st?`<br><small>Temp ${o.st.tempo}. ${E(N(g.H.t))}: ${o.st.s[0].toLowerCase()}. ${E(N(g.B.t))}: ${o.st.s[1].toLowerCase()}</small>`:''}`}</span><span class="pc">${g.p?g.goals.join(':'):''}</span></button>`}).join('');
 const t=new Date(okAt);$('itx').textContent='Son yeniləmə: '+t.toLocaleTimeString('en-GB')+'. Hesablar avtomatik gəlir.'}
const dec=m=>{m=+m;return m?m>0?1+m/100:1+100/-m:null};
async function detail(g){const d=await get('all/summary?event='+g.id),subs=[],sh=[];(d.commentary||[]).forEach(c=>{const p=c.play,i=g.names.indexOf(p?.team?.displayName);if(i<0||!/^(shot|goal|penalty---)/.test(p.type?.type))return;sh.push({i,q:chance(c.text),h:p.period?.number>1?3:1,m:mins(p.clock?.displayValue)})});Object.assign(cache[g.id]??={},{sh,at:Date.now()});
 (d.keyEvents||[]).filter(k=>k.type?.type==='substitution').forEach(k=>{const i=g.ids.indexOf(k.team?.id),[a,b]=(k.participants||[]).map(p=>p.athlete);if(i<0||!a)return;subs.push({h:k.period?.number>1?3:1,m:mins(k.clock?.displayValue),i,k:'n',txt:`${a.displayName} girdi${b?', '+b.displayName+' çıxdı':''}`})});
 const o=d.pickcenter?.[0],od=o&&[dec(o.homeTeamOdds?.moneyLine),dec(o.drawOdds?.moneyLine),dec(o.awayTeamOdds?.moneyLine)],ro=d.rosters||[],info=[0,1].map(i=>{const t=ro.find(r=>r.team?.id===g.ids[i]);return{f:t?.formation,x:(t?.roster||[]).filter(p=>p.starter).map(p=>p.athlete.displayName)}});return{subs,od:od?.every(v=>v>1)?od:null,info}}
function apply(g,x){A.put(v=>{const old=v.ev.filter(e=>e.k==='x'&&(e.h<g.p||e.h===g.p&&e.m<g.m)),line=past(g);
  Object.assign(v,{auto:true,h:g.p,b:g.m,t0:Date.now(),run:g.p===1||g.p===3,ev:[...g.ev,...(x?x.subs:v.ev.filter(e=>e.txt)),...(line.length?line:old),...shots(g)].sort((a,b)=>a.h-b.h||a.m-b.m)})});
 const X=shots(g).map(e=>e.v[2]),s=g.st,row=(n,k,u='')=>s[0][k]==null?'':`<span>${n}</span><span>${s[0][k]}${u}</span><span>${s[1][k]}${u}</span>`,N=[g.H,g.B].map(q=>A.nm(q.t));
 $('lst').innerHTML=(g.p?`<div class="stt"><span class="mut">Oyunun statistikası</span><span class="mut">Ev</span><span class="mut">Qonaq</span>${row('Topa sahiblik','possessionPct','%')+row('Zərbə','totalShots')+row('Dəqiq zərbə','shotsOnTarget')+(X[0]!=null?`<span>Qol şansı (xG)</span><span>${X[0].toFixed(1)}</span><span>${X[1].toFixed(1)}</span>`:'')+row('Künc','wonCorners')+row('Fol','foulsCommitted')}</div>`:'')+(x?x.info.map((t,i)=>t.x.length?`<p><b>${A.esc(N[i])}${t.f?', sxem '+A.esc(t.f):''}:</b> ${A.esc(t.x.join(', '))}</p>`:'').join(''):'');
 if(x?.od&&!A.S.od.every(v=>+v>1)&&A.S.lg===g.k[0]){A.S.od=x.od.map(v=>+v.toFixed(2));A.redo()}}
const cur=()=>games.find(g=>g.k[0]===A.S.lg&&g.k[1]===String(A.S.h)&&g.k[2]===String(A.S.a));
async function follow(){const g=cur();document.body.classList.toggle('auto',!!g);$('lst').hidden=!g;if(!g){watch=null;$('las').textContent='';return}
 if(watch!==g.id){watch=g.id;$('lst').innerHTML=''}$('las').textContent='Bu oyun avtomatik izlənir, heç nə yazmaq lazım deyil.';let x=null;try{x=await detail(g)}catch{}if(cur()?.id===g.id)apply(g,x)}
async function poll(){if(busy||document.hidden)return;busy=true;try{const ds=[...new Set([day(0),day(9)])],r=await Promise.allSettled(ds.map(d=>get(`all/scoreboard?dates=${d}&limit=300`))),ok=r.filter(z=>z.status==='fulfilled');if(!ok.length)throw 0;
  const m=new Map;ok.flatMap(z=>z.value.events||[]).forEach(e=>{try{const g=read(e);if(g)m.set(g.id,g)}catch{}});games=[...m.values()];okAt=Date.now();list();await follow();list()}
 catch{$('indi').hidden=false;if(!okAt)$('itx').textContent='Canlı mənbəyə qoşulmaq alınmadı, yenidən yoxlanılır. Aşağıda oyunu əl ilə qeyd edə bilərsən.';document.body.classList.remove('auto');if(okAt)$('itx').textContent='Canlı mənbəyə qoşulmaq alınmadı. Son məlumat: '+new Date(okAt).toLocaleTimeString('en-GB')+'. Yenidən yoxlanılır.'}finally{busy=false}}
let next=0;const loop=setInterval(()=>{if(!A||Date.now()<next)return;next=Date.now()+(games.some(g=>g.p>0&&g.p<4)?2e4:6e4);poll()},1000);
async function boot(){while(!window.MOS)await new Promise(r=>setTimeout(r,100));const m=await fetch('espn.json').then(r=>r.json());ID=m.teams;A=window.MOS;
 $('ili').onclick=e=>{const b=e.target.closest('.fx'),g=b&&games.find(z=>z.id===b.dataset.id);if(!g)return;A.open(...g.k);follow();$('canli').scrollIntoView()};
 ['lg','h','a'].forEach(i=>$(i).addEventListener('change',()=>setTimeout(follow,50)));['hi','fx'].forEach(i=>$(i).addEventListener('click',()=>setTimeout(follow,50)));document.addEventListener('visibilitychange',()=>{if(!document.hidden)next=0})}
boot()}
