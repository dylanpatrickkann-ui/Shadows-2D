'use strict';
const M=InteriorModel,$=id=>document.getElementById(id),cv=$('view'),g=cv.getContext('2d'),K=220/150;
let history=null,ri=0,selected=null,frames={},image=new Image(),scale=3,origin=0,drag=null,dirty=false;
const room=()=>history?.level.rooms[ri];
const status=s=>$('status').textContent=s;
const snap=v=>Math.round(v/Math.max(.1,Number($('snap').value)||1))*Math.max(.1,Number($('snap').value)||1);
const point=e=>{const b=cv.getBoundingClientRect();return{x:snap((e.clientX-b.left)/scale),y:snap((e.clientY-b.top)/scale+origin)};};
function entries(){const r=room();if(!r)return[];return[...(r.props||[]).map((o,i)=>({kind:'props',i,o})),...(r.npcs||[]).map((o,i)=>({kind:'npcs',i,o})),...(r.triggers||[]).map((o,i)=>({kind:'triggers',i,o})),...Object.entries(r.spawns||{}).map(([i,o])=>({kind:'spawns',i,o}))];}
function current(){return entries().find(e=>e.kind===selected?.kind&&e.i===selected?.i);}
function base(o,seen=new Set()){
 if(o.on_top){if(seen.has(o))return o.pos||{x:0,y:190};seen.add(o);const parent=(room().props||[]).find(p=>p.id===o.on_top.of);if(parent){const b=base(parent,seen),f=frames[parent.sprite];return{x:b.x+(o.on_top.x||0),y:b.y-(f?.h||0)/K+(o.on_top.inset||0)};}}
 const p=o.pos||o;return{x:p.x||0,y:(p.y??190)+(o.sprite&&o.layer!=='wall'?4/K:0)};
}
function bounds(e){const o=e.o;if(o.area)return o.area;const b=base(o),f=frames[o.sprite];return f?{x:b.x-f.w/K/2,y:b.y-f.h/K,w:f.w/K,h:f.h/K}:{x:b.x-4,y:b.y-10,w:8,h:12};}
function box(r,color){g.strokeStyle=color;g.lineWidth=1/scale;g.strokeRect(r.x,r.y-origin,r.w,r.h);}
function sprite(name,x,y,center=false){const f=frames[name];if(!f||!image.complete||!image.naturalWidth)return;g.drawImage(image,f.x,f.y,f.w,f.h,x-(center?f.w/K/2:0),y-origin-f.h/K,f.w/K,f.h/K);}
function draw(){
 const r=room();if(!r)return;scale=Math.min(8,Math.max(1,Number($('zoom').value)||3));origin=Math.max(0,(r.camera?.bounds?.y??100)-15);
 cv.width=Math.ceil(Math.min(4000,r.size.w+30)*scale);cv.height=Math.ceil(Math.min(2000,Math.max(200,(r.floor?.bottom??340)-origin+30))*scale);g.scale(scale,scale);g.imageSmoothingEnabled=false;
 const ft=r.floor?.top??190,fb=r.floor?.bottom??340;g.fillStyle='#25323a';g.fillRect(0,ft-origin,r.size.w,fb-ft);
 for(const b of r.background||[]){const f=frames[b.sprite];if(!f)continue;if(b.floor){for(let y=fb;y>ft;y-=f.h/K)for(let x=0;x<r.size.w;x+=f.w/K){g.save();g.beginPath();g.rect(0,ft-origin,r.size.w,fb-ft);g.clip();sprite(b.sprite,x,y);g.restore();}}else if(b.pos){if(b.repeat_x){for(let x=b.pos.x;x<(b.to_x??r.size.w);x+=f.w/K)sprite(b.sprite,x,b.pos.y);}else sprite(b.sprite,b.pos.x,b.pos.y);}}
 const all=entries(),props=all.filter(e=>e.kind==='props');
 // Match the engine's parent-first attachment ordering; attachments sort immediately after their furniture.
 function depth(e){const parent=e.o.on_top&&(r.props||[]).find(p=>p.id===e.o.on_top.of);return(parent?.pos?.y??e.o.pos?.y??0)+(parent?.001:0);}
 props.sort((a,b)=>(a.o.layer==='wall'?-1:0)-(b.o.layer==='wall'?-1:0)||depth(a)-depth(b));
 for(const e of props){const b=base(e.o);sprite(e.o.sprite,b.x,b.y,true);if(e.o.footprint)box(e.o.footprint,'#49d8e5');}
 for(const e of all){if(e.kind==='triggers'&&e.o.area)box(e.o.area,'#ef83b7');if(e.kind==='npcs'||e.kind==='spawns'){const b=base(e.o);g.fillStyle=e.kind==='spawns'?'#79df99':'#c3adff';g.fillRect(b.x-2,b.y-origin-7,4,7);g.font='4px system-ui';g.fillText(e.o.id||e.i,b.x+3,b.y-origin);}}
 if(r.camera?.bounds)box(r.camera.bounds,'#8b95ab');
 for(const l of typeof r.lighting==='object'?r.lighting.sources||[]:[]){const p=(r.props||[]).find(p=>p.id===l.prop),b=p?base(p):{x:0,y:0};const x=b.x+(l.at?.x||0),y=b.y+(l.at?.y||0)-(l.at?.h||0);g.strokeStyle=l.color||'#ffe09b';g.lineWidth=1/scale;g.beginPath();g.ellipse(x,y-origin,l.radius||20,(l.radius||20)*(l.aspect??1),0,0,Math.PI*2);g.stroke();}
 const e=current();if(e)box(bounds(e),'#ffcb70');if(drag?.rect)box(drag.rect,'#ffffff');
}
function refresh(){
 const r=room();if(!r)return;$('rooms').replaceChildren(...history.level.rooms.map((r,i)=>new Option(r.name||r.id,i)));$('rooms').value=ri;
 $('objects').replaceChildren(...entries().map(e=>new Option(e.kind+' � '+(e.o.id||e.i),e.kind+':'+e.i)));if(selected)$('objects').value=selected.kind+':'+selected.i;
 const e=current();$('json').value=JSON.stringify(selected?.kind==='room'?r:e?.o??{},null,2);$('inspectorLabel').textContent=selected?.kind==='room'?'Room JSON (camera, lights, backgrounds.)':'Selected object JSON';
 $('undo').disabled=!history.past.length;$('redo').disabled=!history.future.length;draw();
}
function change(fn){if(!history)return;try{history.commit(fn);dirty=true;refresh();status('Edited. Export the level to keep your changes.');}catch(e){status(e.message);}}
function load(data){if(dirty&&!confirm('Discard unsaved editor changes?'))return;try{history=new M.History(data);ri=0;selected=null;dirty=false;refresh();status('Loaded '+data.id+'. Original fields preserved; preview shows base sprite states.');}catch(e){status(e.message);}}
async function fetchJSON(path){const response=await fetch(path);if(!response.ok)throw Error('Could not load '+path+' ('+response.status+'). Start the server from the repository root.');return response.json();}
function palette(){const q=$('search').value.toLowerCase();$('palette').replaceChildren(...Object.keys(frames).filter(n=>n.includes(q)).map(name=>{const b=document.createElement('button');b.textContent=name;b.onclick=()=>{if(!room())return status('Open or import a level first.');change(()=>{const r=room();r.props??=[];r.props.push({id:M.uniqueId(r,name),sprite:name,atlas:'interior_kit_atlas',pos:{x:snap(r.size.w/2),y:snap(((r.floor?.top??190)+(r.floor?.bottom??340))/2)},solid:false});selected={kind:'props',i:r.props.length-1};});};return b;}));}
$('search').oninput=palette;
$('example').onclick=async()=>{try{load(await fetchJSON('../../content/levels/level4_sneaking_out/level4_sneaking_out.level.json'));}catch(e){status(e.message);}};
$('import').onchange=async e=>{try{const file=e.target.files[0];if(file)load(JSON.parse(await file.text()));}catch(e){status('Import failed: '+e.message);}e.target.value='';};
$('export').onclick=()=>{if(!history)return;const blob=new Blob([JSON.stringify(history.level,null,2)+'\n'],{type:'application/json'}),url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=(history.level.id||'level')+'.level.json';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);dirty=false;status('Downloaded level JSON. Replace its master file, then validate and rebuild.');};
$('rooms').onchange=e=>{ri=Number(e.target.value);selected=null;refresh();};
$('objects').onchange=e=>{const [kind,i]=e.target.value.split(':');selected={kind,i:kind==='spawns'?i:Number(i)};refresh();};
$('roomSettings').onclick=()=>{selected={kind:'room'};refresh();};
$('apply').onclick=()=>{if(!selected||!history)return;try{const value=JSON.parse($('json').value);if(!value||typeof value!=='object'||Array.isArray(value))throw Error('Expected a JSON object.');change(()=>{if(selected.kind==='room')history.level.rooms[ri]=value;else room()[selected.kind][selected.i]=value;});}catch(e){status('Invalid JSON: '+e.message);}};
$('undo').onclick=()=>{history?.undo();selected=null;dirty=true;refresh();};$('redo').onclick=()=>{history?.redo();selected=null;dirty=true;refresh();};
$('duplicate').onclick=()=>{const e=current();if(!e||e.kind==='spawns')return;change(()=>{const o=M.copy(e.o);o.id=M.uniqueId(room(),o.id||'copy');M.move(o,5,5);room()[e.kind].push(o);selected={kind:e.kind,i:room()[e.kind].length-1};});};
$('remove').onclick=()=>{const e=current();if(!e)return;if(e.kind==='props'&&(room().props.some(p=>p.on_top?.of===e.o.id)||(room().lighting?.sources||[]).some(l=>l.prop===e.o.id)))return status('Remove attached props or light bindings before deleting this furniture.');change(()=>{if(e.kind==='spawns')delete room().spawns[e.i];else room()[e.kind].splice(e.i,1);selected=null;});};
$('zoom').oninput=draw;
cv.onpointerdown=e=>{if(!room()||e.button!==0)return;const p=point(e),mode=$('mode').value;
 if(mode==='footprint'&&current()?.kind!=='props')return status('Select a prop before drawing its collision footprint.');
 if(mode==='select'){const hit=entries().reverse().find(e=>{const b=bounds(e);return p.x>=b.x&&p.x<=b.x+b.w&&p.y>=b.y&&p.y<=b.y+b.h;});selected=hit?{kind:hit.kind,i:hit.i}:null;refresh();if(!hit)return;drag={start:p,last:p,mode,object:M.copy(hit.o)};}
 else drag={start:p,mode};cv.setPointerCapture(e.pointerId);
};
cv.onpointermove=e=>{if(!drag)return;const p=point(e);drag.last=p;if(drag.mode!=='select'){drag.rect=M.rect(drag.start,p);draw();}else status('Move by '+(p.x-drag.start.x).toFixed(1)+', '+(p.y-drag.start.y).toFixed(1)+' JSON pixels.');};
cv.onpointerup=e=>{if(!drag)return;const d=drag,p=point(e);drag=null;change(()=>{if(d.mode==='select'){const o=current()?.o;if(o)M.move(o,p.x-d.start.x,p.y-d.start.y);}else{const area=M.rect(d.start,p);if(area.w<.1||area.h<.1)return;if(d.mode==='footprint'){current().o.footprint=area;current().o.solid=true;}else{const r=room();r.triggers??=[];r.triggers.push({id:M.uniqueId(r,'inspect'),on:'interact',once:false,area,effects:[{bark:{speaker:history.level.player?.party?.[0]||'narrator',text:'Something interesting.'}}]});selected={kind:'triggers',i:r.triggers.length-1};}}});};
cv.onpointercancel=()=>{drag=null;draw();};
window.addEventListener('beforeunload',e=>{if(dirty){e.preventDefault();e.returnValue='';}});
(async()=>{try{frames=(await fetchJSON('../../art/atlases/prototype/interior_kit.json')).frames;image.onload=draw;image.onerror=()=>status('Atlas image failed to load. Check the repository server.');image.src='../../art/atlases/prototype/interior_kit_atlas.png';palette();status('Atlas ready. Open the bedroom example or import a level JSON.');}catch(e){status(e.message);}})();
