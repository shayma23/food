// node render.js guests.json outdir
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
(async()=>{const list=JSON.parse(fs.readFileSync(process.argv[2])),out=process.argv[3];fs.mkdirSync(out,{recursive:true});
const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});
await p.goto('file://'+path.resolve(__dirname,'card.html'));
await p.evaluate(()=>Promise.all([...document.fonts].map(f=>f.load())));
const used=new Set();for(const g of list){await p.evaluate(d=>draw(d),g);
let f=g.name;if(used.has(f))f+=' - '+(g.dept||g.role);let k=2,base=f;while(used.has(f))f=base+' '+k++;used.add(f);
await p.screenshot({path:path.join(out,f.replace(/[\/\\:*?"<>|]/g,'-')+'.png')});}
await b.close()})();
