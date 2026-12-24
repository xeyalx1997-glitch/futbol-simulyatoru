// (2) run the page's own in-play model on them (paths are relative to the scratch folder); (3) siqnal_yoxla.py scores the signals
import{readFileSync,writeFileSync}from'node:fs';import{isMainThread,Worker,workerData,parentPort}from'node:worker_threads';
const src=readFileSync('index.html','utf8'),a=src.indexOf('const HZ='),b=src.indexOf('function style(');
const{rate}=new Function('let PRE;'+src.slice(a,b)+';return{rate}')();
if(isMainThread){
 const D=JSON.parse(readFileSync('sig.json')),R=[];let k=4;for(let i=0;i<4;i++)new Worker(new URL(import.meta.url),{workerData:i}).on('message',x=>{R.push(...x);if(!--k){writeFileSync('sig.out.json',JSON.stringify(R));console.log('rows',R.length)}})
}else{const D=JSON.parse(readFileSync('sig.json')).filter((_,i)=>i%4===workerData),out=[];
 for(const[n,d]of D.entries()){const ev=[...d.g.map(e=>({h:e[1]>1?3:1,m:e[2],i:e[0],k:'g'})),...d.r.map(e=>({h:e[1]>1?3:1,m:e[2],i:e[0],k:'r'}))];let H={};
  for(const[h,m]of[...Array(8).keys()].map(i=>[1,8+i*5]).concat([...Array(9).keys()].map(i=>[3,48+i*5]))){
   const bef=e=>e[1]<(h>1?2:1)||e[1]===(h>1?2:1)&&e[2]<=m,X=[0,1].map(i=>{const S=d.x.filter(e=>e[0]===i&&bef(e)),rc=h===1&&m<15?null:S.filter(e=>e[2]>m-15&&(e[1]===(h>1?2:1)||m<60)).length;return{h,m,i,k:'x',v:[S.length,rc,S.reduce((a,e)=>a+e[3],0)]}});
   const f=rate(h,m,[...ev,...X],d.L,30),z=rate(h,m,ev,d.L,30),s=f.soon(),s0=z.soon(),e2=h===1?(m+15<=47?[1,m+15]:[2,m+13]):[2,m>=80?999:m+15];
   for(const i of[0,1]){const y=d.g.some(e=>e[0]===i&&!bef(e)&&(e[1]<e2[0]||e[1]===e2[0]&&e[2]<=e2[1]))?1:0,Y=d.g.some(e=>e[0]===i&&!bef(e))?1:0,pv=H[i+'|'+(m-10)];H[i+'|'+m]=[s[i],f.c.f[i]];
    out.push([workerData*1e5+n,h,m,i,s[i],s0[i],y,1-f.no[i],Y,f.c.g[i]-f.c.g[1-i],f.c.f[i],pv?pv[0]:-1,pv?pv[1]:-1,X[i].v[1]??-1])}}}
 parentPort.postMessage(out)}
