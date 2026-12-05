// Logic-only fallback for environments without Chrome. Rendering calls are stubbed.
// Injects the real masters into readable engine source without producing a playable build.
const fs=require('fs'),vm=require('vm'),path=require('path');
const root=path.resolve(__dirname,'../..');
const {execFileSync}=require('child_process');
const html=execFileSync('python',['-c',"import sys; from pathlib import Path; sys.path.insert(0,'tools'); from build_prototype import inject; print(inject(Path('engine/prototype/index.code.html').read_text())[0])"],{cwd:root,encoding:'utf8',maxBuffer:8*1024*1024});
const script=html.match(/<script>([\s\S]*?)<\/script>/)[1];
const gradient={addColorStop(){}};
const ctx=new Proxy({measureText:s=>({width:String(s).length*8}),getTransform:()=>({a:1,b:0,c:0,d:1,e:0,f:0}),createLinearGradient:()=>gradient,createRadialGradient:()=>gradient,getImageData:()=>({data:new Uint8ClampedArray(4)}),createImageData:(w,h)=>({data:new Uint8ClampedArray(w*h*4)})},{get:(o,k)=>k in o?o[k]:(()=>{})});
const element=()=>({getContext:()=>ctx,addEventListener(){},focus(){},style:{},width:960,height:544,getBoundingClientRect:()=>({left:0,top:0,width:960,height:544})});
const els={};let images=[];const storage={};
const sandbox={console,Math:Object.create(Math),performance:{now:()=>0},setTimeout(){},requestAnimationFrame(){},addEventListener(){},Image:class{constructor(){images.push(this);this.complete=false;this.width=1792;this.height=1792}removeAttribute(){}decode(){return Promise.resolve()}set src(v){this._src=v}get src(){return this._src}},document:{getElementById:id=>els[id]||(els[id]=element()),createElement:element,querySelectorAll:()=>[]},localStorage:{getItem:k=>storage[k]||null,setItem:(k,v)=>storage[k]=v}};
sandbox.HTMLImageElement=sandbox.Image;sandbox.HTMLCanvasElement=class{};sandbox.window=sandbox;vm.createContext(sandbox);
const hook='reset();draw();requestAnimationFrame(loop);';
vm.runInContext(script.replace(hook,'reset();window.__ev=(s)=>eval(s);'),sandbox);
for(const im of images){im.complete=true;im.naturalWidth=im.width;im.onload?.()}
const probe=fs.readFileSync(path.join(__dirname,process.argv[2]||'utilities.js'),'utf8');
const result=sandbox.__ev(probe);for(const c of result.checks)console.log((c.ok?'PASS ':'FAIL ')+c.name+(c.ok?'':' '+JSON.stringify(c.got)));
console.log(`${result.checks.filter(c=>c.ok).length}/${result.checks.length} checks passed (logic only; ${process.argv[2]||'utilities.js'})`);
process.exitCode=result.checks.every(c=>c.ok)?0:1;
