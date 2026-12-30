// Reads Misli's public pre-match football list and pairs it with our matches. A pair needs the same kick-off time and
// similar names (spelled by ear in Azerbaijani); known Misli team ids are remembered in misli-teams.json.
import{readFileSync,writeFileSync,existsSync}from'node:fs';import{execFile}from'node:child_process';
const U='https://apivx.misli.az/api/web/v1/sportsbook/events/SOCCER/1/0';
const get=()=>new Promise((ok,no)=>execFile('curl',['-sf','--compressed','-m','30','-H','X-Domain-Type: MISLI','-H','channel-type: WEB',U],{maxBuffer:1e8},(e,o)=>{try{e?no(e):ok(JSON.parse(o))}catch(x){no(x)}}));
const DROP=/\b(fc|fk|afc|afk|sc|cf|ac|as|kv|the|united|yunayted|city|siti|town|taun|county|kaunti|albion|albiyon|rovers|wanderers|uonderers|uanderers|vonderers)\b/g;
export function sound(s){s=s.toLowerCase().replace(/ş/g,'sh').replace(/ç/g,'ch').replace(/ə/g,'a').replace(/ı/g,'i').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ø/g,'o');const cut=s.replace(DROP,' ').trim();if(cut.replace(/\W/g,'').length>2)s=cut;
 return s.replace(/ght/g,'t').replace(/ough\b/g,'o').replace(/gh/g,'').replace(/th/g,'t').replace(/ph/g,'f').replace(/qu/g,'ku').replace(/sch|sh|ch/g,'S').replace(/c(?=[eiy])/g,'s').replace(/ck|c|q/g,'k').replace(/x/g,'ks').replace(/[wv]/g,'v').replace(/z/g,'s').replace(/j/g,'y').replace(/g/g,'k').replace(/[^a-zS ]/g,'').replace(/[aeiouyh]/g,'').replace(/(.)\1+/g,'$1').replace(/ /g,'')}
const lev=(a,b)=>{let p=[...Array(b.length+1).keys()];for(let i=1;i<=a.length;i++){const q=[i];for(let j=1;j<=b.length;j++)q[j]=Math.min(p[j]+1,q[j-1]+1,p[j-1]+(a[i-1]!==b[j-1]));p=q}return p[b.length]};
export const like=(a,bs)=>Math.max(...bs.map(b=>{const x=sound(a),y=sound(b);if(!x||!y)return 0;const n=Math.min(x.length,y.length),full=1-lev(x,y)/Math.max(x.length,y.length);return Math.max(full,n>=3?.9*(1-lev(x.slice(0,n),y.slice(0,n))/n):0)}));
const prob=o=>{const i=o.map(x=>1/x),t=i[0]+i[1]+i[2];return i.map(x=>x/t)};
export async function misli(games){const D=(await get())?.data?.e;/* late in the evening of a quiet day only a few matches are left */if(!(D?.length>=5))throw Error('short list '+(D?.length||0));
 const ids=existsSync('misli-teams.json')?JSON.parse(readFileSync('misli-teams.json','utf8')):{},out={},weak=[];
 const E=D.map(e=>{const g=(t,s,ov)=>{const m=e.m?.find(m=>m.t===t&&m.st===s&&(ov==null||+m.ov===ov));return m&&[...m.o].sort((a,b)=>a.on-b.on).map(o=>o.od)};return{id:String(e.i),c:e.mbc||1,all:e.m||[],h:e.ph,a:e.pa,hi:e.phi,ai:e.pai,d:e.d,o:g(1,1),dc:g(2,92),au:g(2,785,2.5),kv:g(2,89)}}).filter(e=>e.o?.length===3);
 if(!E.length)throw Error('no match left to start');
 const C=[];for(const g of games)for(const e of E){if(Math.abs(e.d-Date.parse(g.d))>6e5)continue;const[H,A]=g.tk.replace(/#$/,'').split('|'),kh=ids[e.hi],ka=ids[e.ai];if(kh&&kh!==H||ka&&ka!==A)continue;
  const n=[kh?1:like(e.h,[g.h,g.n[0]]),ka?1:like(e.a,[g.a,g.n[1]])],q=prob(e.o),dist=Math.max(...q.map((x,i)=>Math.abs(x-g.w[i])));C.push({g,e,H,A,n,dist,s:n[0]+n[1]-2*dist})}
 C.sort((x,y)=>y.s-x.s);const used=new Set;for(const c of C){if(used.has(c.g.id)||used.has(c.e))continue;const lo=Math.min(...c.n),ok=lo>=.5&&c.n[0]+c.n[1]>=1.25&&c.dist<.2;if(!ok){if(c.s>.7)weak.push(`${c.H} - ${c.A} ? ${c.e.h} - ${c.e.a} ${c.n.map(x=>x.toFixed(2))} ${c.dist.toFixed(2)}`);continue}
  used.add(c.g.id);used.add(c.e);c.e.g=c.g;if(c.dist<.12&&lo>=.6){ids[c.e.hi]=c.H;ids[c.e.ai]=c.A}out[c.g.tk]={d:c.g.d,o:c.e.o,dc:c.e.dc,au:c.e.au,kv:c.e.kv,n:[c.e.h,c.e.a]}}
 writeFileSync('misli-teams.json',JSON.stringify(ids));writeFileSync('misli.json',JSON.stringify({at:new Date().toISOString(),m:out}));
 return{list:E.length,paired:Object.keys(out).length,out,weak,E,left:E.filter(e=>!used.has(e))}}
