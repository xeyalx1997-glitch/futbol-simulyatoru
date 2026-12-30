// Reads SportScore's public widget addresses for the robot (dunya.mjs, emsal.mjs).
import{execFile}from'node:child_process';
// "too many requests" (429) or a passing fault: then everybody waits, twice as long each time, at most four minutes in all. ST counts the answers
export const ST={},ask=u=>new Promise(ok=>execFile('curl',['-s','--compressed','-m','20','-w','\n%{http_code}','https://sportscore.com/api/widget/'+u],{maxBuffer:3e7},(e,o)=>{const i=(o||'').lastIndexOf('\n'),c=(o||'').slice(i+1)||'0';ST[c]=(ST[c]||0)+1;try{ok([c,c==='200'?JSON.parse(o.slice(0,i)):null])}catch{ok([c,null])}}));
let open_=0,pause=15e3,spent=0;export const get=async u=>{for(let n=0;n<5;n++){while(Date.now()<open_)await new Promise(r=>setTimeout(r,open_-Date.now()));const[c,d]=await ask(u);if(!/^(0+|429|5..)$/.test(c)||spent>=24e4)return d;if(Date.now()>=open_){open_=Date.now()+pause;spent+=pause;pause=Math.min(pause*2,9e4)}}return null};
