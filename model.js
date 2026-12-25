/* The forecasting model: everything that turns data into chances. Nothing here touches the page, the scripts in analysis/ run the same code.
   app.js draws the pages, live.js reads the live feeds, sual.js answers typed questions. All of them meet in window.MOS */
{
let M,T=[],FX=[],NB={};
const LN={E0:'İngiltərə, Premyer Liqa',E1:'İngiltərə, Çempionşip',E2:'İngiltərə, Liqa 1',E3:'İngiltərə, Liqa 2',EC:'İngiltərə, Milli Liqa',SP1:'İspaniya, La Liqa',SP2:'İspaniya, Sequnda',I1:'İtaliya, A Seriyası',I2:'İtaliya, B Seriyası',D1:'Almaniya, Bundesliqa',D2:'Almaniya, 2. Bundesliqa',F1:'Fransa, Liqa 1',F2:'Fransa, Liqa 2',T1:'Türkiyə, Super Liqa',N1:'Niderland, Eredivizi',P1:'Portuqaliya, Primeyra',B1:'Belçika, Pro Liqa',G1:'Yunanıstan, Super Liqa',SC0:'Şotlandiya, Premyerşip',SC1:'Şotlandiya, Çempionşip',SC2:'Şotlandiya, Liqa 1',SC3:'Şotlandiya, Liqa 2',AUT:'Avstriya',SUI:'İsveçrə',RUS:'Rusiya',POL:'Polşa',ROM:'Rumıniya',DEN:'Danimarka',SWE:'İsveç',NOR:'Norveç',FIN:'Finlandiya',IRL:'İrlandiya',BRA:'Braziliya',ARG:'Argentina',MEX:'Meksika',USA:'ABŞ, MLS',JAP:'Yaponiya',CHN:'Çin'};
const NM={'Man City':'Manchester City','Man United':'Manchester United',"Nott'm Forest":'Nottingham Forest','Ath Madrid':'Atlético Madrid','Ath Bilbao':'Athletic Bilbao','Paris SG':'Paris Saint-Germain','Ein Frankfurt':'Eintracht Frankfurt',"M'gladbach":'Mönchengladbach','FC Koln':'Köln','Sp Lisbon':'Sporting','Sp Braga':'Braga','Vallecano':'Rayo Vallecano','Espanol':'Espanyol','Sociedad':'Real Sociedad','Betis':'Real Betis','La Coruna':'Deportivo La Coruña','Santander':'Racing Santander','Buyuksehyr':'Başakşehir','Besiktas':'Beşiktaş','Fenerbahce':'Fenerbahçe','Goztep':'Göztepe','St. Gilloise':'Union Saint-Gilloise','For Sittard':'Fortuna Sittard','Azerbaijan':'Azərbaycan','Turkey':'Türkiyə','Wolves':'Wolverhampton','Nijmegen':'NEC','Milan':'AC Milan'};
/* national teams */
`Afghanistan=Əfqanıstan;Albania=Albaniya;Algeria=Əlcəzair;American Samoa=Amerika Samoası;Angola=Anqola;Anguilla=Angilya;Antigua and Barbuda=Antiqua və Barbuda;Armenia=Ermənistan;Australia=Avstraliya;Austria=Avstriya;Bahamas=Baham adaları;Bahrain=Bəhreyn;Bangladesh=Banqladeş;Basque Country=Basklar;Belgium=Belçika;Belize=Beliz;Bermuda=Bermud adaları;Bhutan=Butan;Bolivia=Boliviya;Bosnia and Herzegovina=Bosniya;Botswana=Botsvana;Brazil=Braziliya;British Virgin Islands=Britaniyanın Virgin adaları;Brunei=Bruney;Bulgaria=Bolqarıstan;Cambodia=Kamboca;Cameroon=Kamerun;Canada=Kanada;Cape Verde=Kabo-Verde;Cayman Islands=Kayman adaları;Central African Republic=Mərkəzi Afrika;Chad=Çad;Chile=Çili;China=Çin;Colombia=Kolumbiya;Comoros=Komor adaları;Congo=Konqo;Cook Islands=Kuk adaları;Costa Rica=Kosta Rika;Croatia=Xorvatiya;Cuba=Kuba;Curaçao=Kurasao;Cyprus=Kipr;Czech Republic=Çexiya;DR Congo=Konqo DR;Denmark=Danimarka;Djibouti=Cibuti;Dominica=Dominika;Dominican Republic=Dominikan;Ecuador=Ekvador;Egypt=Misir;El Salvador=Salvador;England=İngiltərə;Equatorial Guinea=Ekvatorial Qvineya;Eritrea=Eritreya;Estonia=Estoniya;Eswatini=Esvatini;Ethiopia=Efiopiya;Faroe Islands=Farer adaları;Fiji=Fici;Finland=Finlandiya;France=Fransa;French Guiana=Fransa Qvianası;Gabon=Qabon;Gambia=Qambiya;Georgia=Gürcüstan;Germany=Almaniya;Ghana=Qana;Gibraltar=Cəbəllütariq;Greece=Yunanıstan;Greenland=Qrenlandiya;Grenada=Qrenada;Guadeloupe=Qvadelupa;Guam=Quam;Guatemala=Qvatemala;Guinea=Qvineya;Guinea-Bissau=Qvineya-Bisau;Guyana=Qayana;Hong Kong=Honq Konq;Hungary=Macarıstan;Iceland=İslandiya;India=Hindistan;Indonesia=İndoneziya;Iran=İran;Iraq=İraq;Isle of Man=Men adası;Israel=İsrail;Italy=İtaliya;Ivory Coast=Kot-d'İvuar;Jamaica=Yamayka;Japan=Yaponiya;Jersey=Cersi;Jordan=İordaniya;Kazakhstan=Qazaxıstan;Kenya=Keniya;Kuwait=Küveyt;Kyrgyzstan=Qırğızıstan;Latvia=Latviya;Lebanon=Livan;Lesotho=Lesoto;Liberia=Liberiya;Libya=Liviya;Liechtenstein=Lixtenşteyn;Lithuania=Litva;Luxembourg=Lüksemburq;Macau=Makao;Madagascar=Madaqaskar;Malawi=Malavi;Malaysia=Malayziya;Maldives=Maldiv adaları;Martinique=Martinik;Mauritania=Mavritaniya;Mauritius=Mavriki;Mexico=Meksika;Mongolia=Monqolustan;Montenegro=Monteneqro;Montserrat=Monserat;Morocco=Mərakeş;Mozambique=Mozambik;Myanmar=Myanma;Namibia=Namibiya;Netherlands=Niderland;New Caledonia=Yeni Kaledoniya;New Zealand=Yeni Zelandiya;Nicaragua=Nikaraqua;Nigeria=Nigeriya;North Korea=Şimali Koreya;North Macedonia=Şimali Makedoniya;Northern Cyprus=Şimali Kipr;Northern Ireland=Şimali İrlandiya;Northern Mariana Islands=Şimali Marian adaları;Norway=Norveç;Palestine=Fələstin;Papua New Guinea=Papua-Yeni Qvineya;Paraguay=Paraqvay;Philippines=Filippin;Poland=Polşa;Portugal=Portuqaliya;Puerto Rico=Puerto Riko;Qatar=Qətər;Republic of Ireland=İrlandiya;Romania=Rumıniya;Russia=Rusiya;Rwanda=Ruanda;Saint Kitts and Nevis=Sent-Kits və Nevis;Saint Lucia=Sent-Lusiya;Saint Martin=Sen-Marten;Saint Vincent and the Grenadines=Sent-Vinsent;San Marino=San-Marino;Saudi Arabia=Səudiyyə Ərəbistanı;Scotland=Şotlandiya;Senegal=Seneqal;Serbia=Serbiya;Seychelles=Seyşel adaları;Sierra Leone=Syerra-Leone;Singapore=Sinqapur;Sint Maarten=Sint-Marten;Slovakia=Slovakiya;Slovenia=Sloveniya;Solomon Islands=Solomon adaları;Somalia=Somali;South Africa=Cənubi Afrika;South Korea=Cənubi Koreya;South Sudan=Cənubi Sudan;Spain=İspaniya;Sri Lanka=Şri-Lanka;Suriname=Surinam;Sweden=İsveç;Switzerland=İsveçrə;Syria=Suriya;São Tomé and Príncipe=San-Tome və Prinsipi;Tahiti=Taiti;Taiwan=Tayvan;Tajikistan=Tacikistan;Tanzania=Tanzaniya;Thailand=Tailand;Timor-Leste=Şərqi Timor;Togo=Toqo;Tonga=Tonqa;Trinidad and Tobago=Trinidad və Tobaqo;Tunisia=Tunis;Turkmenistan=Türkmənistan;Turks and Caicos Islands=Törks və Kaykos adaları;Uganda=Uqanda;Ukraine=Ukrayna;United Arab Emirates=BƏƏ;United States=ABŞ;United States Virgin Islands=ABŞ Virgin adaları;Uruguay=Uruqvay;Uzbekistan=Özbəkistan;Venezuela=Venesuela;Vietnam=Vyetnam;Wales=Uels;Yemen=Yəmən;Zambia=Zambiya;Zanzibar=Zənzibar;Zimbabwe=Zimbabve`.split(';').forEach(x=>{const[k,v]=x.split('=');NM[k]=v});
const nm=t=>NM[t]||t;
const FA=[['ao','Hücumda itkilər','Zədəli və cəzalı əsas hücumçular',0,4],['do','Müdafiədə itkilər','Əsas müdafiəçilər və qapıçı',0,4],['ft','Fiziki vəziyyət','Yorğunluq, sıx təqvim',-2,2],['mo','Psixoloji durum','Son nəticələr, komandadakı ab-hava',-2,2],['im','Oyunun vacibliyi','Kubok, titul, liqada qalma',-2,2],['ta','Taktika və məşqçi','Rəqibə qarşı oyun planı',-2,2]];
const WX=[['Normal',1],['Yağış',.97],['Güclü yağış, ağır meydan',.93],['Güclü külək',.92],['Qar və şaxta',.92],['Çox isti',.94]];
const K=11,lf=[0];for(let i=1;i<K;i++)lf[i]=lf[i-1]+Math.log(i);
const dc=(x,y,r)=>{let m=[],s=0;for(let i=0;i<K;i++)for(let j=0;j<K;j++){let p=Math.exp(i*Math.log(x)-x-lf[i]+j*Math.log(y)-y-lf[j]);if(i<2&&j<2)p*=i?(j?1-r:1+y*r):(j?1+x*r:1-x*y*r);m.push(p);s+=p}return m.map(p=>p/s)};
/* The score table. u and v are the average goals of both teams. Independent Poisson goals, corrected for how real scores differ from them:
   fewer wins by two or more, more draws. Fitted on past matches of 22 leagues, checked on later ones and on 16 other leagues (analysis/arasdirma.md).
   The averages of the finished table are exactly u and v. With r it is the older Dixon-Coles table: national teams and the two older methods keep it */
const TW=[...Array(K*K).keys()].map(k=>{const i=k/K|0,j=k%K,d=Math.abs(i-j),t=i+j;return Math.exp(-.12*(d>1)-.045*Math.max(d-2,0)-.05*(t<2)+.07*(d<1)-.05*Math.max(t-4,0))});
const raw=(x,y)=>{const a=[Math.exp(-x)],b=[Math.exp(-y)],m=[];for(let i=1;i<K;i++){a[i]=a[i-1]*x/i;b[i]=b[i-1]*y/i}let s=0;for(let k=0;k<K*K;k++)s+=m[k]=a[k/K|0]*b[k%K]*TW[k];return m.map(p=>p/s)};
const mean=m=>{let a=0,b=0;m.forEach((p,k)=>{a+=p*(k/K|0);b+=p*(k%K)});return[a,b]};
const mat=(u,v,r)=>{if(r!=null)return dc(u,v,r);let x=u,y=v;for(let n=0;n<3;n++){const[a,b]=mean(raw(x,y));x*=u/a;y*=v/b}return raw(x,y)};
const wdl=m=>{const o=[0,0,0];m.forEach((p,k)=>{const i=k/K|0,j=k%K;o[i>j?0:i===j?1:2]+=p});return o};
/* YN: model from worldwide results only (pipeline/yeni.py): l league levels [home,away], t club [attack,defence]. Used by 'mix' (geometric mean with the first model) only for clubs without a rating */
const YN={l:{},t:{}},yn=(lg,H,A)=>{const l=YN.l[lg],h=YN.t[H.l+'/'+H.t],a=YN.t[A.l+'/'+A.t];return l&&h&&a?[Math.exp(l[0]+h[0]-a[1]),Math.exp(l[1]+a[0]-h[1])]:null};
/* RT: how strong each team is according to the bookmakers' closing prices of its past matches (pipeline/bazar.py, bazar.json): l league [goals
   level, home edge], t club [strength, openness, own home edge]. This is the 'mix' method; without the file the two older models step in */
const RT={l:{},t:{}},rt=(lg,H,A,nt)=>{const l=RT.l[lg],h=RT.t[H.l+'/'+H.t],a=RT.t[A.l+'/'+A.t];if(!l||!h||!a)return null;const s=(nt?0:l[1]+h[2])+h[0]-a[0],t=l[0]+h[1]+a[1];return[Math.exp((t+s)/2),Math.exp((t-s)/2)]};
/* The same file on cups (EUR) and national teams (INT), the formulas of between() and facing() in bazar.py. k: the clubs' strengths learnt from league
   and cup matches together; g: league -> [home edge, its gap to the others, more goals]; x: clubs outside our leagues; nt: national teams. at: the place, 0 at home, 1 neutral ground, 2 the home side plays
   its European home matches abroad, -1 in the away side's country. g: u Europe, d one country, a other international, f friendly, n national
   teams, p their friendlies; when nobody says it, the two clubs tell */
const FAR=/^(BRA|ARG|MEX|USA|JAP|CHN)$/,land=l=>({E1:'E0',E2:'E0',E3:'E0',EC:'E0',SC1:'SC0',SC2:'SC0',SC3:'SC0',SP2:'SP1',I2:'I1',D2:'D1',F2:'F1'})[l]||l;
const club=q=>{const x=q.l==='X',r=x?q.r:RT.k[q.l+'/'+q.t],l=x?[RT.cup.x,0,0]:RT.g[q.l];return r&&l?{s:r[0],o:r[1],h:l[0],c:l[1],k:l[2]}:null};
const goals2=(s,t)=>[Math.exp((t+s)/2),Math.exp((t-s)/2)];
const cup=(H,A,at,g)=>{const c=RT.cup,x=c&&club(H),z=x&&club(A);if(!z)return null;const eu=q=>!FAR.test(q.l);if(!/^[uaf]$/.test(g||''))g=H.l!=='X'&&H.l===A.l?'s':H.l!=='X'&&land(H.l)===land(A.l)||g?'d':eu(H)&&eu(A)?'u':'a';
 const[k,b]=c.g[g],e=b+c.h*x.h,s=(at<0?-c.rv*e:at?c.n[at-1]:e)+k*(x.s-z.s)+x.c-z.c;return goals2(s,c.m+c.o*(x.o+z.o)+x.k+z.k+c.mm*Math.abs(s)+(g==='f'?c.mf:0))};
const nation=(H,A,at,g)=>{const c=RT.nat,x=c&&RT.nt[H.t],z=x&&RT.nt[A.t];if(!z)return null;const s=c.h*(at>0?0:at<0?-1:1)+c.k*(x[0]-z[0]);return goals2(s,c.m+x[1]+z[1]+c.mm*Math.abs(s)+(g==='p'?c.mf:0))};
const base=(lg,H,A,nt,g)=>{const n=lg==='INT'?nation(H,A,nt,g):lg==='EUR'?cup(H,A,nt,g):rt(lg,H,A,nt);if(n)return n;const e=Math.exp,c=x=>Math.min(1.9,x);
 if(lg==='INT'){const v=nt?0:M.intl.ha,u=M.intl.mu;return[e(c(u+v+H.a-A.d)),e(c(u-v+A.a-H.d)),M.intl.rho]}
 if(lg==='EUR'){if(!H.e||!A.e)return null;let[p,q,b]=M.elo;const d=(H.e-A.e)/400;if(nt)p=q=(p+q)/2;return[e(c(p+b*d)),e(c(q-b*d))]}
 let[p,q]=M.leagues[lg].mu,z=H.h;
 if(nt){p=q=(p+q)/2;z=0}
 const l=p+H.a-A.d+z,k=q+A.a-H.d-z,b=M.b,x=b[1]*(l-k)/2+b[2]*(H.f-A.f)/2,o=[e(c(l+b[0]+x)),e(c(k+b[0]-x)),M.rho],y=nt?null:yn(lg,H,A);return y?[Math.min(5.5,Math.sqrt(o[0]*y[0])),Math.min(5.5,Math.sqrt(o[1]*y[1])),M.rho]:o};
/* adj: what the viewer adds about injuries, form and weather. F: one set of marks per team, wx: weather */
const adj=([x,y,r],F,wx)=>{let u=0,v=0;[0,1].forEach(i=>{const f=F[i],o=-.07*f.ao+.025*f.ft+.02*f.mo+.025*f.im+.025*f.ta,d=.06*f.do-.02*f.ft-.015*f.mo-.015*f.im-.02*f.ta;if(i){v+=o;u+=d}else{u+=o;v+=d}});const c=z=>Math.max(-.4,Math.min(.4,z)),w=WX[wx][1];return[x*Math.exp(c(u))*w,y*Math.exp(c(v))*w,r]};
/* BK: latest bookmaker odds, key "league/home|league/away": {o:[home,draw,away],u:[line,over,under]|null,d:kick-off}. A cup tie of two clubs of one
   league ends with #, otherwise it would be taken for their league match */
const bkey=(H,A,l)=>H.l+'/'+H.t+'|'+A.l+'/'+A.t+(l==='EUR'&&H.l===A.l?'#':'');
const BK={},bk=(H,A,l)=>{const b=H&&A&&BK[bkey(H,A,l)];return b&&Date.parse(b.d)>Date.now()-216e5?b:null};
/* MI: Misli.az odds, same keys: o home/draw/away, dc 1X/12/X2, au under/over 2.5, kv both score yes/no. Shown only, never used by the model. Hidden after kick-off or when older than a day */
const MI={m:{},at:0},mi=(H,A,l)=>{const b=H&&A&&MI.m[bkey(H,A,l)];return b&&Date.parse(b.d)>Date.now()&&Date.now()-MI.at<864e5?b:null},od=v=>v.toFixed(2).replace('.',',');
/* LU: how much further the home side is from its usual eleven than the away side (0-1). Effect measured on 9,836 matches; smaller when odds already reflect the line-ups. */
const LU={},lu=(L,H,A,odds)=>{const d=H&&A&&LU[H.l+'/'+H.t+'|'+A.l+'/'+A.t];if(!d)return L;const k=(odds?.15:.31)*d.d;return[L[0]*Math.exp(-k),L[1]*Math.exp(k),L[2]]};
/* the scoring rates of a match before kick-off, put together here and nowhere else. l league, H and A teams, d kick-off, at and c (g) as in cup(); what
   is not given comes from its calendar row. v: what the viewer has set on the match page {F, wx, nt: place, od: own odds}. Odds say nothing about a
   match moved to another place */
let FI;const row=(l,H,A)=>(FI??=FX.reduceRight((m,x)=>{const h=ref(x[0],x[2]),a=ref(x[0],x[3]);return h&&a?m.set(bkey(h,a,x[0]),x):m},new Map)).get(bkey(H,A,l));
const rates=({l,H,A,d,at,c,x=row(l,H,A)},v)=>{const p=at??x?.[8]?.[1]??0,q=v?.nt??p,off=q!==p,b=off?null:bk(H,A,l),o=v?.od||(off?null:b?.o||x?.[6]);let z=base(l,H,A,q,c??x?.[8]?.[2]);if(!z)return null;if(v)z=adj(z,v.F,v.wx);
 z=mix(z,o,v?.od?null:b?b.u:x?.[7],share(l,d||b?.d||x?.[1]));return off||l==='EUR'||l==='INT'?z:lu(z,H,A,o)};
const over=(s,line)=>{let p=Math.exp(-s),c=p;for(let k=1;k<=line;k++)c+=p*=s/k;return 1-c};
/* fair: chances behind the odds. The margin is taken out with a power, so long shots lose more of it than favourites. Against dividing evenly,
   the forecast error fell in each of three periods of 93,552 matches (analysis/ceki.py) */
const fair=o=>{let a=.5,b=2;for(let n=0;n<30;n++){const k=(a+b)/2;o.reduce((s,v)=>s+v**-k,0)>1?a=k:b=k}const q=o.map(v=>v**-a),t=q.reduce((x,y)=>x+y);return q.map(v=>v/t)};
/* behind: average goals of both teams for a table in which home minus away chance is g and the chance of more than l goals is q (dr: the draw
   chance is q instead). Newton on two numbers: goals together and their ratio */
const more=(m,l)=>m.reduce((s,p,k)=>s+((k/K|0)+k%K>l?p:0),0);
const behind=(g,q,l,u,v,r,dr)=>{const f=r==null?raw:(x,y)=>dc(x,y,r),e=(s,z)=>{const m=f(Math.exp((s+z)/2),Math.exp((s-z)/2)),p=wdl(m);return[p[0]-p[2]-g,(dr?p[1]:more(m,l))-q]},lim=(x,m)=>Math.max(-m,Math.min(m,x)),h=1e-3;let s=Math.log(u*v),z=Math.log(u/v);
 for(let n=0;n<25;n++){const w=e(s,z);if(Math.abs(w[0])+Math.abs(w[1])<1e-7)break;const a=e(s+h,z).map((x,i)=>(x-w[i])/h),b=e(s,z+h).map((x,i)=>(x-w[i])/h),d=a[0]*b[1]-b[0]*a[1],D=Math.abs(d)<1e-6?1e-6:d;s=Math.max(-3,Math.min(3.6,s-lim((w[0]*b[1]-b[0]*w[1])/D,.4)));z=lim(z-lim((a[0]*w[1]-w[0]*a[1])/D,.4),5)}
 const x=Math.exp((s+z)/2),y=Math.exp((s-z)/2);return r==null?mean(raw(x,y)):[x,y]};
/* mix: our own goals [x,y] with the odds o (home, draw, away), u (goal line, over, under), d days before kick-off. On the day the odds alone are
   the most exact there is, adding our own forecast only made them worse (25,790 matches). Days earlier they still move, so our own forecast gets a
   share w: in leagues 7% for each day, 30% at most; in cups and national teams 17% three days ahead, 35% a week, 53% two weeks (5,682 matches). Without a goal line the draw chance tells the number of goals better than our own forecast does */
const rated=l=>l==='EUR'?!!RT.cup:l==='INT'?!!RT.nat:true,share=(l,t)=>{const d=t?(Date.parse(t)-Date.now())/864e5-.5:0;return!(d>0)||!rated(l)?0:l==='EUR'||l==='INT'?Math.min(.6,d/(d+12)):Math.min(.3,d*.07)};
const mix=([x,y,r],o,u,w=0)=>{o=o&&o.map(Number);if(!o||!o.every(v=>v>1))return[x,y,r];const i=fair(o),m=mat(x,y,r),P=wdl(m),g=w*(P[0]-P[2])+(1-w)*(i[0]-i[2]);let l=2.5,q;
 if(u&&u.length>2&&u[1]>1&&u[2]>1&&u[0]%1===.5){l=u[0];q=w*more(m,l)+(1-w)*fair(u.slice(1))[0]}
 else if(r!=null)q=more(m,l);else{const[a,b]=behind(i[0]-i[2],i[1],0,x,y,r,1),t=a+b,f=(.7*(.757*t+.544)+.3*(x+y))/t;q=more(mat(a*f,b*f),l)}
 return[...behind(g,q,l,x,y,r),r]};
/* find a team by league and name; clubs of a cup match are written league/name, clubs from outside our leagues X/number. key: the same the other way */
let TI;const find=(l,t)=>l==='EUR'?T.find(q=>q.t===t&&q.k):(TI??=new Map([...T].reverse().map(q=>[q.l+'/'+q.t,q]))).get(l+'/'+t);
const key=q=>q.l==='X'?'X/'+q.id:q.l+'/'+q.t;
const ref=(l,t)=>{if(l!=='EUR')return find(l,t);const[a,...b]=t.split('/'),n=b.join('/');return a==='X'?T.find(q=>q.id===n):find(a,n)};
/* In-play model: each minute has its own goal rate, which moves with the score, red cards, shots and shot locations.
   Fitted on 10,828 matches with minute-by-minute events (built on 8,926, checked on the 1,902 latest, then refitted on all). Red cards: until
   25 Dec 2026 scored penalties had been counted as red cards too, which made a red card look far too weak (own goals -19%, rival's +26%; really -45%, +58%). T1, T2: share of goals still to come at each minute. */
const HZ={K1:[0,5,10,15,20,25,30,35,40,45,47,49,52],T1:[0.4444,0.4094,0.3641,0.3163,0.27,0.2244,0.1791,0.1319,0.0826,0.0349,0.0173,0.0069,0.0],K2:[45,50,55,60,65,70,75,80,85,90,92,94,96,98,102],T2:[0.5556,0.5074,0.4508,0.3943,0.3387,0.2862,0.2344,0.1831,0.1295,0.0746,0.0528,0.0291,0.0122,0.0049,0.0],s1:0.4444,a:[[0.089,-0.008,0.015,0,-0.142,-0.187,-0.105],[-0.011,0.083,0.066,-0.036,-0.104,-0.111,-0.167]],sh:0.227,re:0.023,xg:-0.01,rd:[-0.599,-0.192],or:[0.458,0.141],lt:[0.059,-0.086,0.023]};
const lerp=(x,K,T)=>{if(x<=K[0])return T[0];for(let i=1;i<K.length;i++)if(x<=K[i])return T[i-1]+(T[i]-T[i-1])*(x-K[i-1])/(K[i]-K[i-1]);return 0},mass=(h,m)=>h===4?0:h<2?lerp(h?m:0,HZ.K1,HZ.T1)+1-HZ.s1:lerp(m,HZ.K2,HZ.T2),LATE=lerp(75,HZ.K2,HZ.T2);
/* Walk forward from remaining share ms to stop, tracking every score; r: base rates, d0: current lead of the home team. */
function walk(ms,stop,r,d0,n=60){const G=8;let P=new Float64Array(G*G),nx=[0,0],al=1;P[0]=1;const D=(ms-stop)/n;if(D<=0)return{P,nx,al,G};
 for(let s=0;s<n;s++){const m=ms-(s+.5)*D,a=HZ.a[m>1-HZ.s1?0:1],lt=m<LATE,R=[];for(let d=-3;d<=3;d++){const f=k=>r[k?1:0]*D*Math.exp(a[(k?-d:d)+3]+(lt?HZ.lt[(k?-d:d)<0?0:d?1:2]:0));R.push([f(0),f(1)])}
  const Q=new Float64Array(G*G),z=R[Math.max(-3,Math.min(3,d0))+3];nx[0]+=al*z[0];nx[1]+=al*z[1];al*=1-z[0]-z[1];
  for(let i=0;i<G;i++)for(let j=0;j<G;j++){const p=P[i*G+j];if(!p)continue;const[x,y]=R[Math.max(-3,Math.min(3,d0+i-j))+3];Q[i*G+j]+=p*(1-x-y);Q[Math.min(G-1,i+1)*G+j]+=p*x;Q[i*G+Math.min(G-1,j+1)]+=p*y}P=Q}
 return{P,nx,al,G}}
/* Scale so that at 0-0 before kick-off each team's expected goals equal the pre-match forecast. */
const AK={};function anchor(PR){PR=PR.slice(0,2);const k=PR.map(x=>x.toFixed(4)).join();if(AK[k])return AK[k];const f=[1,1];for(let t=0;t<2;t++){const{P,G}=walk(1,0,PR.map((x,i)=>x*f[i]),0),e=[0,0];P.forEach((p,i)=>{e[0]+=p*Math.floor(i/G);e[1]+=p*(i%G)});f[0]*=PR[0]/e[0];f[1]*=PR[1]/e[1]}return AK[k]=PR.map((x,i)=>x*f[i])}
function rate(h,m,ev,PR,n=60){const c={g:[0,0],r:[0,0],x:[null,null],f:[1,1]};
 ev.forEach(e=>{if(e.h>h||e.h===h&&e.m>m+.001)return;if(e.k==='x')c.x[e.i]=e.v;else if(e.k==='g'||e.k==='r')c[e.k][e.i]++});
 const ms=mass(h,m),done=1-ms,B=anchor(PR),r=[0,1].map(i=>{const o=1-i,v=c.x[i],e=9.2*B[i]**.6;if(v&&done>0)c.f[i]=Math.exp(HZ.sh*Math.log((4+v[0])/(4+e*done))+(v[1]==null||h<2&&m<15?0:HZ.re*Math.log((3+v[1])/(3+e*15/95)))+HZ.xg*Math.log((.5+(v[2]??.115*v[0]))/(.5+B[i]*done)));
  return B[i]*c.f[i]*Math.exp((c.r[i]?HZ.rd[0]:0)+(c.r[i]>1?HZ.rd[1]:0)+(c.r[o]?HZ.or[0]:0)+(c.r[o]>1?HZ.or[1]:0))}),d=c.g[0]-c.g[1];
 const read=(stop,n)=>{const{P,nx,al,G}=walk(ms,stop,r,d,n),w=[0,0,0],no=[0,0],fs={};let o3=0;P.forEach((p,k)=>{const i=Math.floor(k/G),j=k%G,x=c.g[0]+i,y=c.g[1]+j;w[x>y?0:x===y?1:2]+=p;if(!i)no[0]+=p;if(!j)no[1]+=p;fs[x+':'+y]=p;if(x+y>2)o3+=p});return{w,no,fs,o3,nx:[nx[0],al,nx[1]],none:P[0]}};
 return{c,done,...read(0,n),soon:()=>{const s=read(h<2?(h?m:0)+15<=47?mass(1,(h?m:0)+15):mass(3,m+13):h===3&&m>=80?0:mass(3,m+15),24);return[1-s.no[0],1-s.no[1],s.none]}}}
function style(c,PR,done){const[a,b]=c.x;if(!a||!b||a[0]+b[0]<4||done<.15)return null;const z=a[1]!=null&&b[1]!=null?1:0,n=PR.map(p=>9.2*p**.6*(z?15/95:done)),t=(8+a[z]+b[z])/(8+n[0]+n[1]),sh=(3+a[z])/(6+a[z]+b[z]);
 return{tempo:t>1.2?'yüksək':t<.88?'sakit':'normal',s:[sh,1-sh].map(q=>q>.6?'Hücum edir, təzyiq göstərir':q<.4?'Müdafiəyə çəkilib':'Bərabər oyun'),z}}
/* Distance between the two lines of the live chart (chance of the next goal in points, minutes 10-79), up to this many: of 100 next goals how many the
   stronger side scored, how many the other, how often there was no goal any more (1,902 matches, analysis/canli_reqem.mjs) */
const DIFF=[[10,38,36,26],[20,46,32,22],[30,50,29,21],[40,55,28,17],[50,67,18,15],[60,68,20,12],[101,82,13,4]];
/* The two alerts that held up minute by minute on 1,902 unseen matches (analysis/canli_reqem.mjs), counted when first shown:
   next = 15-minute chance 35%+ and gap 50+: up to minute 60: that side scored next in 77% (rival 15%; minutes 60-80: 57%, rival 11%, no more goals 32%, so those carry a note); res = a result at 90%+: right in 92%. */
const RATE={next:.77,rival:.15,res:.92};function strongSig(h,m,ev,PR){if(h<1||h>3||m<10)return[];const R=rate(h,m,ev,PR,30),[a,no,b]=R.nx,g=(a-b)/(a+b),out=[];if(m<80&&Math.abs(g)>=.5){const i=g>0?0:1,q=R.soon()[i];if(q>=.35)out.push({k:'next',i,p:i?b:a,q})}
 const k=R.w.findIndex(x=>x>=.9);if(k>=0)out.push({k:'res',i:k,p:R.w[k]});return out.map(x=>({...x,s:[...R.c.g],r:[...R.c.r]}))}
/* Replay of a finished match with the same rule; an alert counts once it has held for two minutes. */
function replay(ev,PR,fin){const out=[],on={},T=[];for(let m=10;m<=45;m++)T.push([1,m]);for(let m=46;m<88;m++)T.push([3,m]);const G=ev.filter(e=>e.k==='g');T.forEach(([h,m],t)=>strongSig(h,m,ev,PR).forEach(x=>{const id=x.k+x.i,l=on[id];if(l===true)return;if(l!==t-1){on[id]=t;return}on[id]=true;const n=G.find(e=>e.h>h||e.h===h&&e.m>m),w=fin[0]>fin[1]?0:fin[0]===fin[1]?1:2;out.push({k:x.k,i:x.i,m,s:x.s,p:+x.p.toFixed(3),n:n?[n.i,Math.floor(n.m)+1]:null,y:x.k==='next'?+(n?.i===x.i):+(w===x.i)})}));return out}
/* the answer for a live match: the side more likely to score next, its chance and a plain word for it. s = strong signal */
const LVL={lo:'vurmaya da bilər',md:'vura bilər',hi:'çox güman vuracaq'};
function verdict(h,m,ev,PR,fr){if(h>3)return{c:'end'};const x=rate(h,m,ev,PR,30).nx,i=x[0]>=x[2]?0:1,p=x[i?2:0],c=per(p)>=65?'hi':per(p)>=50?'md':'lo';return{c,i,p,o:x[i?0:2],no:x[1],t:LVL[c],s:!fr&&strongSig(h,m,ev,PR).some(z=>z.k==='next'),fr}}
/* the two lowest Scottish leagues are left out of "does not lose": neither the live feed nor Misli has them, so nobody could say how they ended.
   A league whose results are older than 60 days is left out too */
const today=()=>{const d=new Date;return`${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')}`};
const lastOf=l=>l==='INT'?M.intl.last:M.leagues[l].last,old=l=>l==='EUR'||l==='INT'&&rated(l)?!rated(l):(Date.parse(today())-Date.parse(lastOf(l)))/864e5>60;

/* ---- what can be asked about a match ---- */
/* kind -> [does the score i:j fulfil it, its name for the teams n]. o and u: more or fewer goals than the line l */
const c1=v=>String(v).replace('.',','),ASK={'1':[(i,j)=>i>j,n=>n[0]+' qalib gəlir'],x:[(i,j)=>i===j,()=>'Heç-heçə'],'2':[(i,j)=>i<j,n=>n[1]+' qalib gəlir'],'1x':[(i,j)=>i>=j,n=>n[0]+' uduzmur'],x2:[(i,j)=>i<=j,n=>n[1]+' uduzmur'],'12':[(i,j)=>i!==j,()=>'Heç-heçə olmur'],
 b:[(i,j)=>i>0&&j>0,()=>'Hər iki komanda qol vurur'],h:[i=>i>0,n=>n[0]+' qol vurur'],a:[(i,j)=>j>0,n=>n[1]+' qol vurur']};
const ask=q=>{const l=+q.slice(1);return ASK[q]||(q[0]==='o'?[(i,j)=>i+j>l,()=>`${c1(l)} üst, ən azı ${Math.ceil(l)} qol`]:[(i,j)=>i+j<l,()=>l<1?'Oyunda qol olmur':`${c1(l)} alt, ən çoxu ${Math.floor(l)} qol`])};
const won=(q,s)=>ask(q)[0](...s),label=(q,n)=>ask(q)[1](n),KINDS=['1','x','2','1x','x2','o1.5','o2.5','o3.5','u2.5','u3.5','b','h','a'];
/* D: list of [home goals, away goals, chance] */
const chance=(D,q)=>{const f=ask(q)[0];return D.reduce((s,[i,j,p])=>s+(f(i,j)?p:0),0)},cells=m=>m.map((p,k)=>[k/K|0,k%K,p]),chances=D=>Object.fromEntries(KINDS.map(q=>[q,chance(D,q)]));
/* The forecast a match has at the chosen chance t (in percent, compared the way it is shown, rounded). w: the likelier winner, n: the same side does
   not lose, g: the hardest goal line that still reaches t. REC: of 100 such forecasts how many came true at 50, 65, 80 and 90%+, 51,630 past
   matches of leagues, cups and national teams (analysis/secim.py, the same rule). LREC: the same during a match, 1,902 matches; NREC: the side named
   for the next goal, at any chance, 50%+ and 65%+ (both analysis/canli_reqem.mjs) */
const TH=[50,65,80,90],GOAL=['o3.5','u2.5','o2.5','b','u3.5','o1.5'],per=p=>Math.round(p*100);
const pick=(P,k,t)=>{const h=P['1']>=P['2'],q=k==='w'?h?'1':'2':k==='n'?h?'1x':'x2':GOAL.find(q=>per(P[q])>=t)||(P.h>=P.a?'h':'a');return per(P[q])>=t?q:null};
/* all kinds together: the win, or "does not lose" when the win is not that likely, and the goals */
const picks=(P,k,t)=>(k==='all'?[pick(P,'w',t)||pick(P,'n',t),pick(P,'g',t)]:[pick(P,k,t)]).filter(Boolean);
const REC={"all":[62,74,84,93],"w":[63,75,88,93],"n":[77,78,87,94],"g":[58,74,84,92]},LREC=[71,78,87,93],NREC={0:48,50:58,65:70};
/* Misli's price for a forecast, if it has one */
const priced=(b,q)=>{const v=!b?0:q==='1'?b.o?.[0]:q==='x'?b.o?.[1]:q==='2'?b.o?.[2]:q==='1x'?b.dc?.[0]:q==='12'?b.dc?.[1]:q==='x2'?b.dc?.[2]:q==='u2.5'?b.au?.[0]:q==='o2.5'?b.au?.[1]:q==='b'?b.kv?.[0]:0;return v>1?v:null};
/* the surest forecast the robot writes down for each match (scripts/log.mjs), only of kinds that came true in 90 of 100 when 90%+ was said */
const SURE={'1':(i,j)=>i>j,'1X':(i,j)=>i>=j,'12':(i,j)=>i!==j,hs:i=>i>0,as:(i,j)=>j>0,u4:(i,j)=>i+j<5,h2:i=>i<3,a2:(i,j)=>j<3},top=m=>Object.keys(SURE).filter(k=>M.ev.mix.mk[k][1]>=.9).map(k=>[k,m.reduce((s,p,n)=>s+(SURE[k](n/K|0,n%K)?p:0),0)]).sort((a,b)=>b[1]-a[1])[0];
/* ---- the data ---- */
async function load(){const get=f=>fetch(f+'.json').then(r=>r.ok?r.json():Promise.reject(Error(f+' '+r.status))),may=f=>get(f).catch(()=>({}));
 const[a,b,c,book,mis,yeni,bazar,news]=await Promise.all([get('meta'),get('teams'),get('fixtures'),may('book'),may('misli'),may('yeni'),may('bazar'),may('news')]);M=a;T.push(...b);FX.push(...c);NB=news;Object.assign(BK,book.m||{});
 /* some leagues reach the calendar file only a day or two ahead: take their games from the odds file */
 const seen=new Set(FX.map(x=>x[0]+'|'+x[2]+'|'+x[3]+'|'+x[1].slice(0,7)));for(const k in BK){const[a,b]=k.split('|'),i=a.indexOf('/'),l=a.slice(0,i);if(!LN[l]||b.slice(0,i+1)!==l+'/'||k.endsWith('#')||Date.parse(BK[k].d)<Date.now())continue;const h=a.slice(i+1),w=b.slice(i+1);if(!seen.has(l+'|'+h+'|'+w+'|'+BK[k].d.slice(0,7)))FX.push([l,BK[k].d,h,w,0,'',null])}FX.sort((x,y)=>Date.parse(x[1])-Date.parse(y[1]));
 if(mis.m){MI.m=mis.m;MI.at=Date.parse(mis.at)}if(yeni.t&&Date.now()-Date.parse(yeni.at)<864e6)Object.assign(YN,yeni);if(bazar.t&&Date.now()-Date.parse(bazar.at)<3e9)Object.assign(RT,bazar);
 /* clubs from outside our leagues join the others; q.k: the club can be put into a cup match */
 for(const i in RT.cup?RT.x:{}){const[t,a,b,c]=RT.x[i];T.push({l:'X',t,id:i,r:[a,b],land:c,m:[]})}T.forEach(q=>q.k=RT.cup?!!club(q):!!q.e)}
/* small leagues: the feed's English name -> country, competition */
const WC='Algeria=Əlcəzair;Australia=Avstraliya;Bahrain=Bəhreyn;Bangladesh=Banqladeş;ENG=İngiltərə;English=İngiltərə;Egypt=Misir;Ethiopia=Efiopiya;Indonesia=İndoneziya;Iran=İran;Iraq=İraq;Israel=İsrail;Jordan=İordaniya;Kuwait=Küveyt;Lebanon=Livan;Libya=Liviya;Malaysia=Malayziya;Mali=Mali;Morocco=Mərakeş;Nigeria=Nigeriya;Northern Ireland=Şimali İrlandiya;Oman=Oman;Qatar=Qətər;Saudi Arabia=Səudiyyə;Saudi=Səudiyyə;Singapore=Sinqapur;South Africa=Cənubi Afrika;Thai=Tailand;Thailand=Tailand;Tunisia=Tunis;Turkish=Türkiyə;United Arab Emirates=BƏƏ;UAE=BƏƏ;Vietnam=Vyetnam;Welsh=Uels;Zambia=Zambiya'.split(';').map(x=>x.split('=')).sort((a,b)=>b[0].length-a[0].length),
 WD=[[/(Professional|Premier|Super|Pro)[ -]League/,(_,w)=>({Professional:'Peşəkar',Premier:'Premyer',Super:'Super',Pro:'Pro'})[w]+' Liqa'],[/Adnoc /,''],[/Ligue Professionnelle/,'Liqa'],[/Stars League/,'Ulduzlar Liqası'],[/National Champion League/,'V-Liqa'],[/National League/,'Milli Liqa'],[/Premiere Division/,'Premyer divizion'],[/Leumit League/,'Leumit Liqası'],[/B League/,'B Liqası'],[/League/,'Liqa'],[/Division (\d)/,(_,n)=>n+(n<3?'-ci':'-cü')+' divizion'],[/ Group (\w)/,', $1 qrupu'],[/North$/,'Şimal'],[/South$/,'Cənub'],[/^Cup$/,'Kubok'],[/Cup$/,'Kuboku']],
 wln=l=>{const c=WC.find(c=>new RegExp('^'+c[0]+'(i|n|an|ian)? ').test(l));return c?c[1]+', '+WD.reduce((s,w)=>s.replace(...w),l.replace(new RegExp('^'+c[0]+'(i|n|an|ian)? '),'')):l==='The Botola Pro'?'Mərakeş, Botola Pro':l};
const lnm=l=>l==='EUR'?'Kubok oyunu':l==='INT'?'Milli komandalar':LN[l]||l;
window.MOS={get M(){return M},get NB(){return NB},T,FX,BK,MI,LU,RT,LN,FA,WX,lnm,wln,nm,ref,find,key,row,bkey,bk,mi,od,rates,rated,old,mat,wdl,mix,over,fair,rate,style,verdict,strongSig,replay,RATE,DIFF,ask,won,label,cells,chances,chance,pick,picks,per,TH,REC,LREC,NREC,priced,top};
MOS.ready=load();
}
