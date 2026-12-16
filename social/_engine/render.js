// node render.js plan.json out_dir [times...]  -> stills if times given, else all frames as jpg
const {chromium}=require('playwright');const fs=require('fs');
(async()=>{const [plan,out,...ts]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto(`http://127.0.0.1:8765/motion.html?plan=${plan}&sub=${ts.length?1:3}`);await p.evaluate(()=>window.ready);
const total=await p.evaluate(()=>window.TOTAL);const ev=await p.evaluate(()=>window.EVENTS);fs.writeFileSync(out+'/events.json',JSON.stringify({total,ev}));
const times=ts.length?ts.map(Number):[...Array(Math.round(total*30)).keys()].map(i=>i/30);
for(let i=0;i<times.length;i++){const d=await p.evaluate(async t=>{await renderAt(t);return document.getElementById('c').toDataURL('image/jpeg',0.92)},times[i]);
 fs.writeFileSync(`${out}/f${String(i).padStart(5,'0')}.jpg`,Buffer.from(d.split(',')[1],'base64'))}
await b.close();console.log('done',times.length)})();
