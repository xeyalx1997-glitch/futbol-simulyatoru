/* The live feeds. Reads ESPN's public scoreboard and SportScore from the viewer's browser and keeps the list of today's games up to date.
   Draws nothing: after every reading it calls MOS.news(), which app.js answers */
{
const API='https://site.api.espn.com/apis/site/v2/sports/soccer/';
let A,ID={},CP={},NAT={},LG={},YER={},games=[],busy=false,okAt=0,bad=false,wbad=false,wOk=0,open=null,XI={},HU={};
const get=async u=>{const c=new AbortController,t=setTimeout(()=>c.abort(),12000);try{const r=await fetch(API+u,{signal:c.signal});if(!r.ok)throw Error(r.status);return await r.json()}finally{clearTimeout(t)}};
const day=h=>new Date(Date.now()+h*36e5).toLocaleDateString('en-CA',{timeZone:'America/New_York'}).replaceAll('-','');
const mins=s=>{const m=/(\d+)(?:'?\+(\d+))?/.exec(s||'');return m?Math.max(0,+m[1]-.5+(+m[2]||0)):0};
const phase=s=>s.type.state==='pre'?0:s.type.state==='post'?4:/HALFTIME/.test(s.type.name)?2:s.period>=2?3:1;
const dead=s=>/POSTPONED|CANCEL|ABANDON|SUSPEND/.test(s.type.name);
/* The feed's uid names the competition. CP (espn.json, cup): its number -> [short name, group, name on the page] for cups and national teams, LG: our
   leagues. By name a club is looked for only there: women's and youth teams are called the same but have numbers of their own */
const team=(t,cp,lg)=>{const k=ID[t.id];if(k)return A.find(k[0],k[1]);const x=cp&&A.T.find(q=>q.id===t.id);if(x||!cp&&!lg)return x||null;const q=A.T.filter(x=>x.t===t.displayName&&x.l!=='INT'&&x.l!=='X');return q.length===1?q[0]:null};
/* a league match, or a cup tie (EUR), also between two clubs of one league. In a competition we do not know it is a league match only when the calendar has it */
const league=(H,B,cp,lg,date)=>!H||!B?null:H.l===B.l&&H.l!=='X'&&(lg||!cp&&A.FX.some(x=>x[0]===H.l&&x[2]===H.t&&x[3]===B.t&&Math.abs(Date.parse(x[1])-Date.parse(date))<2e8))?H.l:H.k&&B.k?'EUR':null;
/* Where a match is played: 0 at home, 1 neutral ground, 2 the home side plays its European home matches abroad, -1 in the away side's country. The
   feed's own neutral flag is always "no", the stadium's country tells it. The same rules as place() in pipeline/kubok.py */
function place([s,g],stage,land,H,B,N){const Y=YER;if(g==='n'||g==='p'){const is=n=>n===land||n===Y.say[land];return!land||is(N[0])?0:is(N[1])?-1:1}
 if(Y.always.includes(s)||stage==='final'&&!Y.own.includes(s)||Y.two.includes(s)&&stage.startsWith('semifinal'))return 1;
 const at=q=>(Y.land[q.l]||[]).includes(land.split(' ')[0]);return!land||(H.l==='X'?!H.land||H.land===land:at(H))?0:at(B)?-1:g==='u'?2:1}
function read(e){const c=e.competitions[0],h=c.competitors.find(t=>t.homeAway==='home'),a=c.competitors.find(t=>t.homeAway==='away'),slug=e.season?.slug||'',no=/~l:(\d+)/.exec(e.uid||'')?.[1],cp=CP[no],lg=LG[no],names=[h.team.displayName,a.team.displayName],n=[h,a].map(t=>NAT[t.team.id]&&A.find('INT',NAT[t.team.id]));let H,B,k;
 if(n[0]&&n[1]){[H,B]=n;k='INT'}else{H=team(h.team,cp,lg);B=team(a.team,cp,lg);k=league(H,B,cp,lg,e.date)}
 if(!k||dead(e.status))return null;
 const p=phase(e.status),m=p===2?45:p===4?90:p===0?0:mins(e.status.displayClock),ids=[h.team.id,a.team.id],goals=[+h.score||0,+a.score||0],ev=[];
 (c.details||[]).forEach(d=>{const i=ids.indexOf(d.team?.id);if(i<0||d.shootout)return;const mm=mins(d.clock?.displayValue),hh=/^4[5]'\+/.test(d.clock?.displayValue||'')||mm<45?1:3,base={h:hh,m:mm,i,b:parseInt(d.clock?.displayValue)||0};if(d.scoringPlay)ev.push({...base,k:'g',own:d.ownGoal});else if(d.redCard)ev.push({...base,k:'r'})});
 if(p===0&&c.odds?.[0])learn(H,B,k,e.date,c.odds[0]);
 fixGoals(ev,goals,p,m);const x=/AET|PEN/.test(e.status.type.name),gl=ev.filter(v=>v.k==='g'),st=t=>Object.fromEntries((t.statistics||[]).map(s=>[s.name,+s.displayValue]));
 /* s90 = score after 90 minutes of a match that needed extra time or penalties, only when every goal has its minute */
 const cup=k==='EUR'||k==='INT',at=cup&&(cp||k==='INT')?place(cp||['','n'],slug,(c.venue||e.venue)?.address?.country||'',H,B,names):0;
 return{id:e.id,l:k,at,g:cp?.[1],cn:cup&&cp?.[2],x,s90:x&&gl.every(v=>v.b)?[0,1].map(i=>gl.filter(v=>v.i===i&&v.b<=90).length):null,fr:/friendly/.test(slug)||/[fp]/.test(cp?.[1]||''),H,B,p,m,goals,ev,date:e.date,ids,names,st:[st(h),st(a)],clock:e.status.displayClock}}
/* the score is the truth: move own goals to the side they counted for, then add or drop until it agrees */
function fixGoals(ev,goals,p,m){const n=i=>ev.filter(e=>e.k==='g'&&e.i===i).length;for(const e of ev)if(e.own&&n(e.i)>goals[e.i]&&n(1-e.i)<goals[1-e.i])e.i=1-e.i;
 [0,1].forEach(i=>{while(n(i)>goals[i])ev.splice(ev.findLastIndex(e=>e.k==='g'&&e.i===i),1);while(n(i)<goals[i])ev.push({h:p===4?3:p===2?1:p,m:p===2?45:m,i,k:'g'})});ev.sort((a,b)=>a.h-b.h||a.m-b.m)}
/* bookmaker odds from the feed; only taken before kick-off, so in-play prices never replace them */
const dec=m=>{m=m==='EVEN'||m==='even'?100:+m;return m?+(m>0?1+m/100:1+100/-m).toFixed(3):null};
const tid=(H,B)=>H.l+'/'+H.t+'|'+B.l+'/'+B.t;
function price(o){if(!o)return null;const v=k=>o.moneyline?.[k]?.close?.odds??o[k==='draw'?'drawOdds':k+'TeamOdds']?.moneyLine,q=['home','draw','away'].map(k=>dec(v(k)));if(!q.every(x=>x>1))return null;
 const line=parseFloat(String(o.total?.over?.close?.line??o.overUnder??'').replace(/^o/,'')),a=dec(o.total?.over?.close?.odds??o.overOdds),b=dec(o.total?.under?.close?.odds??o.underOdds);return{o:q,u:line%1===.5&&a>1&&b>1?[line,a,b]:null}}
const LT={};function learn(H,B,l,date,o){const p=price(o),k=A.bkey(H,B,l);if(p){A.BK[k]={...p,d:date};LT[k]=Date.now()}}
const pre=g=>g.W?g.PR:A.rates({l:g.l,H:g.H,A:g.B,d:g.date,at:g.at,c:g.g});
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
function past(g){const L=cache[g.id]?.sh,out=[];if(!L?.length)return(cache[g.id]?.log||[]).slice(0,-1).flatMap(q=>[0,1].map(i=>({h:q.m>45?3:1,m:q.m,i,k:'x',v:[q.n[i],null,null]})));if(!L?.length||L.length<.7*(tot(g)||[0]).reduce((a,b)=>a+b,0))return out;const at=(h,m)=>{const r=recent(L,h,m),X=xg(L,z=>z.h<h||z.h===h&&z.m<=m);[0,1].forEach(i=>out.push({h,m,i,k:'x',v:[L.filter(z=>z.i===i&&(z.h<h||z.h===h&&z.m<=m)).length,r&&r[i],X[i]]}))};
 for(let m=5;m<(g.p===1?g.m:46);m+=2.5)at(1,m);if(g.p>2)for(let m=46;m<g.m;m+=2.5)at(3,m);return out}
/* matches outside ESPN's list: rates from our worldwide results model (dunya.json), live score and bookmakers' prices from SportScore's
   public API. Asked by the match's own id: by team names it may answer with an older meeting of the same clubs */
let W=[],WA=0,wRaw=new Map,wAt=0;const SC=x=>'https://sportscore.com/api/widget/match/?sport=football&'+(x.k?'id='+x.k:'slug='+x.s);
/* several bookmakers -> one price without the margin: the middle chance of every outcome, and the middle of the goal totals their lines mean.
   Lines may be 2, 2.25, 2.5 or 2.75: on whole and quarter lines a part of the stake comes back */
const mid=a=>{const v=[...a].sort((x,y)=>x-y),n=v.length;return n%2?v[n>>1]:(v[n/2-1]+v[n/2])/2};
function goalsOf([line,a,b]){const q=A.fair([1+a,1+b])[0],f=Math.round(line*4)%4,P=s=>{if(f===2)return A.over(s,line);const k=Math.round(line),hi=A.over(s,k),eq=A.over(s,k-1)-hi;return f===0?hi/(1-eq):f===1?hi/(1-eq/2):(hi+eq/2)/(1-eq/2)};let lo=.3,hi=8;for(let n=0;n<26;n++){const z=(lo+hi)/2;P(z)<q?lo=z:hi=z}return(lo+hi)/2}
function market(o){const R=(o?.w||[]).filter(r=>r.every(v=>v>1)).map(A.fair);if(!R.length)return null;const p=[0,1,2].map(i=>mid(R.map(r=>r[i]))),t=p[0]+p[1]+p[2],U=(o.u||[]).filter(r=>r.every(v=>v>0)&&r[0]>=1&&r[0]<=6).map(goalsOf),q=U.length?A.over(mid(U),2.5):0;return{o:p.map(v=>t/v),u:q>0&&q<1?[2.5,1/q,1/(1-q)]:null,n:R.length}}
const rowsOf=r=>{const M=r?.odds?.markets||[],f=(k,c)=>(M.find(q=>q.key===k)?.rows||[]).map(z=>c.map(v=>+z[v]||0));return{w:f('1x2',['home','draw','away']),u:f('ou',['line','over','under'])}};
/* the rates behind those prices, worked out once per price; our own only when there are none (tested on 3,449 matches of small leagues) */
function blend(x,r){const live=rowsOf(r),o=live.w.length?live:x.o,k=o?JSON.stringify(o)+x.r:'';if(x.bk!==k){x.bk=k;x.mk=o?market(o):null;x.PR=x.mk?A.mix(x.r,x.mk.o,x.mk.u,0):x.r}return x.PR}
/* there 95 may be stoppage or extra time: extra time as a rule follows a level score, so a level score among goals at 91-105 wins; two-leg ties may stand at anything */
const goalsIn=r=>(r?.incidents||[]).filter(e=>e.is_goal&&e.home_score!=null).map(e=>[e.time,e.home_score,e.away_score]).sort((a,b)=>a[0]-b[0]||a[1]+a[2]-b[1]-b[2]),CUP=/cup|copa|coppa|kup|pokal|ta[cç]a|trophy|shield/i;
const at90=G=>{const a=G.filter(q=>q[0]<=90).pop()||[0,0,0],l=a[1]===a[2]?a:G.find(q=>q[0]>90&&q[0]<=105&&q[1]===q[2])||a;return[l[1],l[2]]};
function world(x,r){const s=r?.status||'upcoming',tx=(r?.status_text||'').toLowerCase(),t0=Date.parse(x.d),lm=String(r?.live_minute??''),n=parseInt(lm);let p=s==='finished'?4:s==='live'?(/half.?time|break|^ht$/.test(tx)||/^ht$/i.test(lm)?2:/1st|first/.test(tx)?1:/2nd|second/.test(tx)?3:n>45&&!/^45\+/.test(lm)?3:1):0;const bad=/postpon|cancel|abandon|interrupt|suspend|delay/.test(s+tx),I=r?.incidents||[],G=goalsIn(r),late=I.some(e=>e.time>105),et=/extra|penalt|overtime/.test(tx)||s==='live'&&n>90||s==='finished'&&(late||(G.length||CUP.test(x.l))&&(+r.home_score||0)+(+r.away_score||0)>2+Math.max(0,...G.map(q=>q[1]+q[2])));
 const m=p===2?45:p===4?90:p===0?0:Math.max(0,(n||1)-.5+(/\+/.test(lm)?(parseInt(lm.split('+')[1])||1):0)),goals=[+r?.home_score||0,+r?.away_score||0],ev=[];let last=[0,0];
 (r?.incidents||[]).slice().sort((a,b)=>a.time-b.time||(a.home_score??0)+(a.away_score??0)-(b.home_score??0)-(b.away_score??0)).forEach(e=>{const h=e.time>45?3:1,mm=Math.max(0,e.time-.5);if(e.is_goal&&e.home_score!=null){[e.home_score,e.away_score].forEach((v,i)=>{for(let k=last[i];k<v;k++)ev.push({h,m:mm,i,k:'g'})});last=[e.home_score,e.away_score]}else if(/red/i.test(e.type||'')&&/home|away/.test(e.side))ev.push({h,m:mm,i:e.side==='home'?0:1,k:'r'})});
 fixGoals(ev,goals,p,m);const S=i=>{const f=re=>(r?.stats||[]).filter(q=>re.test(q.label)).map(q=>+q[i])[0],tot=f(/^(total )?shots$/i),on=f(/shots? on (target|goal)/i),off=f(/shots? off (target|goal)/i),bl=f(/block/i)||0;return tot??(on==null&&off==null?null:(on||0)+(off||0)+bl)},st=[S('home'),S('away')];
 return{id:'w'+x.id,W:x,l:'',bad,x:et,s90:et&&p===4&&(late||G.length)?at90(G):null,un:p===4&&!et&&!G.length&&goals[0]+goals[1]>0&&CUP.test(x.l),fr:0,H:{t:x.h},B:{t:x.a},p,m,goals,ev,date:x.d,ids:[],names:[x.h,x.a],st:st.map(v=>v==null?{}:{totalShots:v}),clock:lm?lm+'′':'',PR:blend(x,r),mk:x.mk}}
/* prices move most in the last hour: small leagues' coming matches are asked again every 10 minutes then, the one whose page is open every 2 minutes */
const PA=new Map;async function late(now){const L=W.filter(x=>{const t=Date.parse(x.d),o=open==='w'+x.id;return t>now+6e4&&(o||t<now+36e5)&&now-(PA.get(x.id)||0)>(o?11e4:6e5)}).sort((a,b)=>(open==='w'+b.id)-(open==='w'+a.id)||a.d.localeCompare(b.d)).slice(0,8);
 for(let i=0;i<L.length;i+=4)await Promise.allSettled(L.slice(i,i+4).map(async x=>{PA.set(x.id,now);const r=await fetch(SC(x),{signal:AbortSignal.timeout?.(12000)});if(r.ok){const m=(await r.json()).match;if(rowsOf(m).w.length)wRaw.set(x.id,m)}}))}
/* a page left open reads the robot's files again every half hour. A price this page has read itself later than the file stays */
let RA=Date.now();async function renew(){RA=Date.now();const f=n=>fetch(n+'.json',{cache:'no-cache'}).then(r=>r.ok?r.json():null).catch(()=>null),[j,b,s]=await Promise.all([f('dunya'),f('book'),f('misli')]);
 if(j?.m){W=j.m;WA=Date.parse(j.at)||WA;for(const x of W)if(Date.parse(x.d)>RA&&(x.at||0)>(PA.get(x.id)||0))wRaw.delete(x.id)}
 if(b?.m){const t=Date.parse(b.at);for(const k in b.m)if(!(LT[k]>t))A.BK[k]=b.m[k]}if(s?.m){A.MI.m=s.m;A.MI.at=Date.parse(s.at)}}
async function worldPoll(){const now=Date.now(),on=x=>{const t=Date.parse(x.d),r=wRaw.get(x.id);return t<now+6e4&&t>now-3*36e5&&r?.status!=='finished'};
 if(now-wAt>50e3){wAt=now;const L=W.filter(on).slice(-16);let n=0;for(let i=0;i<L.length;i+=4)await Promise.allSettled(L.slice(i,i+4).map(async x=>{const c=new AbortController,t=setTimeout(()=>c.abort(),12000);try{const r=await fetch(SC(x),{signal:c.signal});if(r.ok){wRaw.set(x.id,(await r.json()).match);n++}}finally{clearTimeout(t)}}));wbad=L.length>0&&!n;if(!wbad)wOk=Date.now()}
 const today=d=>new Date(d).toDateString()===new Date().toDateString();return W.filter(x=>today(x.d)||on(x)).filter(x=>Date.parse(x.d)>now-3*36e5||wRaw.get(x.id)).map(x=>world(x,wRaw.get(x.id))).filter(g=>!g.bad&&!(g.x&&g.p<4))}
/* distance from the usual eleven: starts these players made in the team's last 10 league games against the most-used eleven */
function eleven(g,ro){if(g.l==='INT'||g.l==='EUR')return null;const z=g.ids.map(i=>{const x=(ro.find(r=>r.team?.id===i)?.roster||[]).filter(p=>p.starter).map(p=>p.athlete.id),h=XI[i];if(x.length!==11||!h||h[0]<6)return null;const c=h[1],best=Object.values(c).sort((a,b)=>b-a).slice(0,11).reduce((a,b)=>a+b,0);return{d:1-x.reduce((s,p)=>s+(c[p]||0),0)/best,out:Object.keys(c).filter(p=>c[p]>=.6*h[0]&&!x.includes(p)).length}});
 if(!z[0]||!z[1])return null;return A.LU[tid(g.H,g.B)]={d:z[0].d-z[1].d,z}}
/* line-ups appear about an hour before kick-off: read them once for every listed game */
const got={};async function lineups(L=games){const q=L.filter(g=>!g.W&&g.l!=='INT'&&g.l!=='EUR'&&g.p<4&&!A.LU[tid(g.H,g.B)]&&Date.parse(g.date)-Date.now()<48e5&&Date.now()-(got[g.id]||0)>3e5).slice(0,6);await Promise.allSettled(q.map(async g=>{got[g.id]=Date.now();const d=await get('all/summary?event='+g.id);eleven(g,d.rosters||[])}))}
async function detail(g){const d=await get('all/summary?event='+g.id),subs=[],sh=[];(d.commentary||[]).forEach(c=>{const p=c.play,i=g.names.indexOf(p?.team?.displayName);if(i<0||!/^(shot|goal|penalty---)/.test(p.type?.type))return;sh.push({i,q:chance(c.text),h:p.period?.number>1?3:1,m:mins(p.clock?.displayValue)})});Object.assign(cache[g.id]??={},{sh,at:Date.now(),hs:HUC.shots(d).out});
 (d.keyEvents||[]).filter(k=>k.type?.type==='substitution').forEach(k=>{const i=g.ids.indexOf(k.team?.id),[a,b]=(k.participants||[]).map(p=>p.athlete);if(i<0||!a)return;subs.push({h:k.period?.number>1?3:1,m:mins(k.clock?.displayValue),i,k:'n',txt:`${a.displayName} girdi${b?', '+b.displayName+' çıxdı':''}`})});
 if(d.pickcenter?.[0]&&(g.p===0||!A.bk(g.H,g.B,g.l)))learn(g.H,g.B,g.l,g.date,d.pickcenter[0]);
 const ro=d.rosters||[],info=[0,1].map(i=>{const t=ro.find(r=>r.team?.id===g.ids[i]);return{f:t?.formation,x:(t?.roster||[]).filter(p=>p.starter).map(p=>p.athlete.displayName)}});return{subs,info,lu:eleven(g,ro)}}
/* everything known about the open match: its shots by minute, substitutions and line-ups */
async function follow(){const g=games.find(z=>z.id===open);if(!g||g.W)return;try{const x=await detail(g);cache[g.id].x=x}catch{}}
async function poll(){if(busy||document.hidden)return;busy=true;try{if(Date.now()-RA>18e5)await renew();await late(Date.now()).catch(()=>{});const ds=[...new Set([day(0),day(9)])],r=await Promise.allSettled(ds.map(d=>get(`all/scoreboard?dates=${d}&limit=300`))),ww=await worldPoll().catch(()=>[]),ok=r.filter(z=>z.status==='fulfilled');
  /* a day that could not be read keeps its games as they were at the last reading */
  bad=ok.length<r.length;const m=new Map(bad?games.filter(g=>!g.W).map(g=>[g.id,g]):[]);ok.flatMap(z=>z.value.events||[]).forEach(e=>{try{const g=read(e);if(g)m.set(g.id,g)}catch{}});games=[...m.values(),...ww];if(!bad)okAt=Date.now();A.news();await Promise.all([lineups(),follow()]);A.news()}
 catch{bad=true;A.news()}finally{busy=false}}
let next=0;setInterval(()=>{if(!A?.scan||Date.now()<next)return;next=Date.now()+(games.some(g=>g.p>0&&g.p<4)?2e4:6e4);poll()},1000);
const on=g=>g.p>0&&g.p<4,byTime=(a,b)=>a.h-b.h||a.m-b.m;
async function boot(){A=window.MOS;await A.ready;const f=(n,d)=>fetch(n+'.json').then(r=>r.ok?r.json():d).catch(()=>d);let m,j;[m,XI,HU,j]=await Promise.all([fetch('espn.json').then(r=>r.json()),f('xi',{}),f('hucum',{}),f('dunya',{})]);
 ID=m.teams;NAT=m.nat||{};CP=m.cup||{};YER=m.yer||{};LG=Object.fromEntries(Object.entries(m.slug).filter(q=>!CP[q[0]]));W=j.m||[];WA=Date.parse(j.at)||0;
 Object.assign(A,{on,pre,feed:()=>({at:okAt,bad,wbad}),/* its source has been silent for two minutes */stale:g=>Date.now()-(g.W?wOk:okAt)>12e4,games:()=>games,
  /* ev: goals, cards and the newest shots, enough for the chance right now; line: with every earlier reading of the shots, for the chart */
  ev:g=>[...g.ev,...shots(g)],line:g=>{const z=past(g),now=shots(g);return[...g.ev,...z,...now].sort(byTime)},sh:g=>cache[g.id]?.sh||null,hs:g=>cache[g.id]?.hs||[],more:g=>cache[g.id]?.x||null,
  hu:g=>g.ids.map(i=>HU[i]),ws:g=>wRaw.get(g.W.id)?.stats||[],
  /* the match whose page is open: its details are read at once and then with every reading */
  open(id){if(open===id)return;open=id;if(id)(/^w/.test(id)?late(Date.now()).catch(()=>{}):follow()).then(A.news)},
  /* matches outside ESPN's list by their number, also on another day; mi = Misli's own prices, shown but never used */
  world:id=>{const x=W.find(q=>'w'+q.id===id);return x?world(x,wRaw.get(x.id)):null},wmi:x=>x.mi&&Date.now()-(x.mi.at||WA)<864e5&&Date.parse(x.d)>Date.now()?x.mi:null,
  /* the coming ones, only with bookmakers' prices, for the list on the first page */
  wtop:()=>W.filter(x=>Date.parse(x.d)>Date.now()).map(x=>world(x,wRaw.get(x.id))).filter(g=>g.mk&&!g.bad)});
 /* the rest is used by scripts/log.mjs. Today's games with the forecast the page itself would show */
 A.scan=async d=>{const G=((await get(`all/scoreboard?dates=${d}&limit=300`)).events||[]).flatMap(e=>{try{const g=read(e);return g?[g]:[]}catch{return[]}});for(let i=0;i<G.length;i+=6)await lineups(G.slice(i,i+6));return G.map(g=>{const m=A.mat(...pre(g)),b=A.bk(g.H,g.B,g.l);return{id:g.id,n:g.names,d:g.date,l:g.l,tk:A.bkey(g.H,g.B,g.l),h:g.H.t,a:g.B.t,p:g.p,x:g.x,fr:g.fr,s:g.x?g.s90:g.goals,r:pre(g).slice(0,2),w:A.wdl(m),o2:A.chance(A.cells(m),'o2.5'),t:A.top(m),b:!!b,lu:g.l!=='EUR'&&!!A.LU[tid(g.H,g.B)]}})};
 /* which strong alerts a finished match gave; PR = the scoring rates written before kick-off */
 A.sig=async(d,Q)=>{const G=((await get(`all/scoreboard?dates=${d}&limit=300`)).events||[]).flatMap(e=>{try{const g=read(e);return g&&g.p===4&&!g.x&&!g.fr&&Q[g.id]!==undefined?[g]:[]}catch{return[]}}),out={};for(let i=0;i<G.length;i+=6)await Promise.allSettled(G.slice(i,i+6).map(async g=>{const r=Q[g.id]||pre(g).slice(0,2);await detail(g);out[g.id]=A.replay([...g.ev,...past(g)].sort((a,b)=>a.h-b.h||a.m-b.m),r,g.goals)}));return out};
 /* the same forecasts for matches outside ESPN's list; ow = our rates alone, o = number of bookmakers behind the blend */
 A.renew=renew;A.wscan=()=>W.map(x=>{const r=blend(x),m=A.mat(r[0],r[1]);return{id:x.id,d:x.d,l:x.l,h:x.h,a:x.a,r:r.slice(0,2),w:A.wdl(m),o2:A.chance(A.cells(m),'o2.5'),t:A.top(m),ow:A.wdl(A.mat(x.r[0],x.r[1])),o:x.mk?.n||0}});
 /* finished matches outside ESPN's list, for the signal diary */
 A.wsig=async ids=>{const out={};for(const x of W.filter(x=>ids.includes(x.id))){try{const r=await fetch(SC(x)).then(r=>r.json()),g=world(x,r.match);if(g.p!==4||g.bad||g.un)continue;if(g.x){if(g.s90)out[x.id]={s:g.s90,et:1}}else if(g.goals.every((v,i)=>g.ev.filter(e=>e.k==='g'&&e.i===i&&e.m<90.6||0).length<=v))out[x.id]={s:g.goals,sg:A.replay(g.ev,g.PR,g.goals)}}catch{}}return out};
 A.news();document.addEventListener('visibilitychange',()=>{if(!document.hidden)next=0})}
boot()}
