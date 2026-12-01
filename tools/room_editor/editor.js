'use strict';
const $=id=>document.getElementById(id),copy=x=>JSON.parse(JSON.stringify(x));
let doc=null,revision=null,path=null,token=null,saved='',past=[],future=[],selection=[],drag=null,busy=false;
const bridge=()=>$('game').contentWindow.roomEditor;
const currentRoom=()=>doc.rooms.find(r=>r.id===$('room').value);
const get=(o,p)=>p.reduce((v,k)=>v[k],o);
const note=s=>$('status').textContent=s;
const dirty=()=>doc&&JSON.stringify(doc)!==saved;
async function api(url,options){const r=await fetch(url,options),d=await r.json();if(!r.ok)throw Error(d.error);return d;}
function checkpoint(){past.push(copy(doc));if(past.length>100)past.shift();future=[];}
function flags(){$('dirty').textContent=dirty()?'Unsaved changes':'';$('undo').disabled=!past.length;$('redo').disabled=!future.length;}
function render(){try{bridge().selected=selection;bridge().load(doc,$('room').value,true);flags();}catch(e){note(e.message);}}
function options(){
 const list=$('objects');list.replaceChildren();
 const add=(label,p)=>{const o=document.createElement('option');o.textContent=label;o.value=JSON.stringify(p);list.append(o);};
 add('Room settings',[]);
 for(const o of bridge().objects())add(`${o.path[0]} · ${o.value.id||o.value.label||o.path.at(-1)}`,o.path);
 if([...list.options].some(o=>o.value===JSON.stringify(selection)))list.value=JSON.stringify(selection);else selection=[];
 inspect();
}
function inspect(){
 const value=get(currentRoom(),selection);$('inspector').value=JSON.stringify(value,null,2);$('quick').replaceChildren();
 const at=value.pos||value.at||value.area||(selection[0]==='spawns'?value:null)||(Number.isFinite(value.x)?value:null);
 const fields=[];if(at)for(const k of ['x','y'])fields.push([k,at,k]);
 if(['props','npcs'].includes(selection[0]))fields.push(['Scale',value,'scale']);
 if(!selection.length)fields.push(['Hero scale',value,'hero_scale']);
 for(const [label,obj,key]of fields){const l=document.createElement('label');l.textContent=label;const input=document.createElement('input');input.type='number';input.step=key.includes('scale')||key==='scale'?'0.05':'1';input.value=obj[key]??1;
 input.onchange=()=>{const n=Number(input.value);if(!Number.isFinite(n))return;checkpoint();obj[key]=n;render();inspect();};l.append(input);$('quick').append(l);}
 bridge().selected=selection;
}
async function load(newPath){
 if(dirty()&&!confirm('Discard unsaved edits? Export first to keep a copy.')){$('level').value=path;return;}
 try{const data=await api('/api/level?path='+encodeURIComponent(newPath));path=newPath;doc=data.document;revision=data.revision;saved=JSON.stringify(doc);past=[];future=[];selection=[];
 $('room').replaceChildren();for(const r of doc.rooms){const o=document.createElement('option');o.value=r.id;o.textContent=r.name||r.id;$('room').append(o);}
 bridge().load(doc,$('room').value);options();flags();note('Loaded '+path+'\nEdit source JSON; changes are not committed.');
 }catch(e){note(e.message);}
}
$('level').onchange=()=>load($('level').value);
$('room').onchange=()=>{selection=[];bridge().load(doc,$('room').value);options();};
$('objects').onchange=()=>{selection=JSON.parse($('objects').value);inspect();};
$('apply').onclick=()=>{try{const v=JSON.parse($('inspector').value),r=currentRoom();if(!selection.length&&v.id!==r.id)throw Error('Keep room id unchanged.');checkpoint();if(!selection.length)doc.rooms[doc.rooms.indexOf(r)]=v;else{const p=selection.slice(0,-1);get(r,p)[selection.at(-1)]=v;}render();options();}catch(e){note('Inspector: '+e.message);}};
function restore(from,to){if(!from.length)return;to.push(copy(doc));doc=from.pop();if(!doc.rooms.some(r=>r.id===$('room').value))$('room').value=doc.rooms[0].id;render();options();}
$('undo').onclick=()=>restore(past,future);$('redo').onclick=()=>restore(future,past);
$('save').onclick=async()=>{if(busy||!doc)return;busy=true;$('save').disabled=true;try{const d=await api('/api/save',{method:'POST',headers:{'Content-Type':'application/json','X-Editor-Token':token},body:JSON.stringify({path,revision,document:doc})});revision=d.revision;saved=JSON.stringify(doc);flags();note('Saved '+path+'\nContent validation passed. Review git diff before committing.\n'+d.validation);}catch(e){note(e.message);}finally{busy=false;$('save').disabled=false;}};
$('reload').onclick=()=>load(path);
$('export').onclick=()=>{const url=URL.createObjectURL(new Blob([JSON.stringify(doc,null,2)+'\n'],{type:'application/json'}));const a=document.createElement('a');a.href=url;a.download=path.split('/').at(-1);a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);};
$('guides').onchange=()=>bridge().guides=$('guides').checked;
$('play').onclick=()=>{const b=bridge();b.play(!b.playing);$('play').textContent=b.playing?'Stop playtest':'Playtest';for(const el of document.querySelectorAll('aside input,aside textarea'))el.disabled=b.playing;for(const id of ['save','apply','objects','room','level','undo','redo','zoomIn','zoomOut'])$(id).disabled=b.playing;note(b.playing?'Playtest uses a temporary game state. Stop resets it; room edits are preserved.':'Editing paused game state.');};
function zoom(d){const r=currentRoom();if(!r.camera||typeof r.camera!=='object'){note('This room uses the legacy camera. Set an explicit camera object in Room settings before using zoom controls.');return;}checkpoint();r.camera.zoom=Math.max(.2,Math.round(((r.camera.zoom||1)+d)*10)/10);render();inspect();}
$('zoomIn').onclick=()=>zoom(.1);$('zoomOut').onclick=()=>zoom(-.1);
function moveTarget(v){if(v.on_top)throw Error('This prop is anchored on another prop. Edit on_top offsets in the inspector.');return v.pos||v.at||v.area||(selection[0]==='spawns'?v:null)||(Number.isFinite(v.x)&&Number.isFinite(v.y)?v:null);}
function offset(v,at,dx,dy){at.x+=dx;at.y+=dy;if(v.footprint&&at!==v.footprint){v.footprint.x+=dx;v.footprint.y+=dy;}}
window.addEventListener('message',e=>{if(e.origin!==location.origin||e.source!==$('game').contentWindow||!e.data.roomEditor||!doc)return;
 const m=e.data;if(m.type==='keyboard'){window.dispatchEvent(new KeyboardEvent('keydown',m));return;}
 try{if(m.type==='pointerdown'){if(!m.hit)return;selection=m.hit;$('objects').value=JSON.stringify(selection);inspect();const v=get(currentRoom(),selection),at=moveTarget(v);if(!at)return;checkpoint();drag={world:m.world,start:copy(v),path:selection};}
 else if(m.type==='pointermove'&&drag){const snap=Number($('snap').value)||0,round=x=>snap?Math.round(x/snap)*snap:x;const r=currentRoom(),p=drag.path;get(r,p.slice(0,-1))[p.at(-1)]=copy(drag.start);const v=get(r,p),at=moveTarget(v);offset(v,at,round((drag.start.pos?.x??drag.start.at?.x??drag.start.area?.x??drag.start.x)+m.world.x-drag.world.x)-at.x,round((drag.start.pos?.y??drag.start.at?.y??drag.start.area?.y??drag.start.y)+m.world.y-drag.world.y)-at.y);render();inspect();}
 else if(m.type==='pointerup'||m.type==='pointercancel')drag=null;
 }catch(err){drag=null;note(err.message);}
});
window.addEventListener('keydown',e=>{if(/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;if((e.ctrlKey||e.metaKey)&&e.key==='s'){e.preventDefault();$('save').click();}if((e.ctrlKey||e.metaKey)&&e.key==='z'){e.preventDefault();$(e.shiftKey?'redo':'undo').click();}const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]}[e.key];if(delta&&selection.length&&!bridge().playing){e.preventDefault();const v=get(currentRoom(),selection),at=moveTarget(v);if(at){checkpoint();const n=e.shiftKey?10:1;offset(v,at,delta[0]*n,delta[1]*n);render();inspect();}}});
window.addEventListener('beforeunload',e=>{if(dirty()){e.preventDefault();e.returnValue='';}});
(async()=>{try{const data=await api('/api/levels');token=data.token;for(const l of data.levels){const o=document.createElement('option');o.value=l.path;o.textContent=l.title;$('level').append(o);}while(!bridge())await new Promise(r=>setTimeout(r,100));const preferred=data.levels.find(l=>l.id==='prologue_party')||data.levels.find(l=>l.id==='emera_drone_bay')||data.levels[0];$('level').value=preferred.path;await load(preferred.path);}catch(e){note(e.message);}})();
