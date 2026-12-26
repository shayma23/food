// node render.js guests.json outdir [background.png] [scale]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const [,,src,out,bg=path.join(__dirname,'bg.jpg'),scale='2']=process.argv;const list=JSON.parse(fs.readFileSync(src));fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:+scale});
await p.goto('file://'+path.resolve(__dirname,'card.html'));
const uri=(f,m)=>`url(data:image/${m};base64,${fs.readFileSync(f).toString('base64')})`;
await p.evaluate(([t,g])=>{const e=document.getElementById('c');e.style.setProperty('--t',t);e.style.backgroundImage=g;return Promise.all([...document.fonts].map(f=>f.load()))},[uri(path.join(__dirname,'title.png'),'png'),uri(bg,bg.endsWith('png')?'png':'jpeg')]);
const used=new Set();for(const g of list){await p.evaluate(async d=>{draw(d);await Promise.all([...document.images].map(i=>i.decode()))},g);
let f=g.file||g.name;if(used.has(f))f+=' - '+(g.dept||g.role);let k=2,base=f;while(used.has(f))f=base+' '+k++;used.add(f);
await p.screenshot({path:path.join(out,f.replace(/[\/\\:*?"<>|]/g,'-')+'.png')});}
await b.close()})();
