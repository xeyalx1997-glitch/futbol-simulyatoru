/* Reads ESPN's shot descriptions: side, kind of attack, player. Used by the page and by scripts/xi.mjs.
   VAL = share of such shots that were goals, 296,799 shots of 11,873 matches (analysis/hucum.py) */
(()=>{const VAL={P:.76,six:.29,through:.27,fast:.30,centre:.135,angle:.077,side:.061,out:.036};
const parse=(type,text)=>{const t=(text||'').toLowerCase().split('assisted by'),b=t[0],a=t[1]||'',all=b+' '+a,m=/(left|right) side of the|difficult angle(?: and long range)? on the (left|right)/.exec(b),z=/^penalty/.test(type)||/penalty/.test(b)&&/converts/.test(b)?'P':/six yard|very close/.test(b)?'six':/difficult angle/.test(b)?'angle':/cent(re|er) of the box/.test(b)?'centre':/side of the box/.test(b)?'side':'out',
 k=/corner$|following a corner/.test(all.trim())&&/following a corner/.test(all)?'corner':/fast break/.test(all)?'fast':/with a cross/.test(a)?'cross':/through ball/.test(a)?'through':'other';
 return{z,k,s:z==='P'||!m?'C':(m[1]||m[2])==='right'?'R':'L',q:z==='P'?VAL.P:k==='fast'?Math.max(VAL.fast,VAL[z]):k==='through'?Math.max(VAL.through,VAL[z]):VAL[z],g:+(/^goal/.test(type)||/scored/.test(type))}};
/* every shot of an ESPN summary: i team, h half, m minute, n player */
const shots=d=>{const c=d.header?.competitions?.[0]?.competitors||[],T=['home','away'].map(w=>c.find(x=>x.homeAway===w)?.team),out=[];for(const e of d.commentary||[]){const p=e.play,ty=p?.type?.type||'';if(!/^(shot|goal|penalty---)/.test(ty))continue;const i=T.findIndex(t=>t&&t.displayName===p.team?.displayName);if(i<0)continue;const x=/(\d+)(?:'\+(\d+))?/.exec(p.clock?.displayValue||'');out.push({i,h:p.period?.number>1?3:1,m:x?+x[1]+(+x[2]||0):0,n:p.participants?.[0]?.athlete?.displayName||'',...parse(ty,e.text)})}return{ids:T.map(t=>t?.id),out}};
/* running record of a team: older matches fade by 5% a match. n matches, s danger by side, k danger by kind, g goals, p player:[shots,danger,goals] */
const add=(H,S)=>{const r=v=>Math.round(v*100)/100;H??={n:0,s:{R:0,L:0,C:0},k:{},g:0,p:{}};H.n=r(H.n*.95+1);H.g=r(H.g*.95+S.reduce((a,x)=>a+x.g,0));for(const o of[H.s,H.k])for(const k in o)o[k]=r(o[k]*.95);for(const k in H.p){H.p[k]=H.p[k].map(v=>r(v*.95));if(H.p[k][0]<1)delete H.p[k]}
 for(const x of S){H.s[x.s]=r(H.s[x.s]+x.q);H.k[x.k]=r((H.k[x.k]||0)+x.q);if(x.n){const p=H.p[x.n]??=[0,0,0];p[0]=r(p[0]+1);p[1]=r(p[1]+x.q);p[2]=r(p[2]+x.g)}}return H};
/* what the page needs: six most dangerous players */
const brief=H=>({n:H.n,s:[H.s.R,H.s.L,H.s.C],k:H.k,g:H.g,p:Object.entries(H.p).sort((a,b)=>b[1][1]*.6+b[1][2]*.4-a[1][1]*.6-a[1][2]*.4).slice(0,4)});
globalThis.HUC={VAL,parse,shots,add,brief}})();
