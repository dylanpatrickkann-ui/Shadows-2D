// Injected inside the engine closure by the localhost editor only. Never shipped.
// Talks to editor.js with postMessage. Coordinates sent to the editor are authored level units (room JSON).
window.roomEditor = {
  playing:false, selected:null, hover:null, guides:true, source:null, roomId:null, error:null,
  layers:{prop:true,npc:true,spawn:true,collider:true,trigger:true,exit:true,light:true,enemy:true,footprint:true,background:true},
  COLORS:{prop:'#72d9ff',npc:'#b99cff',spawn:'#8cff9e',collider:'#ff6b6b',trigger:'#ffcf5a',exit:'#5af0ff',light:'#ffe9a8',enemy:'#ff8bd0',footprint:'#ff9a4d',background:'#8aa0b4'},
  load(level,roomId,keepHero=false){
    try {
      const previous=keepHero?{x:p.x,z:p.z}:null;
      const doc=JSON.parse(JSON.stringify(level));
      for(const r of doc.rooms)if(r.painted)for(const l of [r.painted,...(r.painted.layers||[])])l.image='/repo/'+l.image;
      const key=LEVEL_BY_ID[doc.id];
      if(!key)throw Error('This level is not registered in LEVEL_BY_ID yet. Finish its JSON migration first.');
      const entry=LEVELS[key];
      entry.rooms=buildLevel(doc);entry.start=roomId;entry.spawn=Object.keys(doc.rooms.find(r=>r.id===roomId).spawns||{})[0];
      this.source=level;this.roomId=roomId;this.error=null;
      HERO=doc.player.party[0];begin(key);enter(roomId);
      if(previous){p.x=previous.x;p.z=previous.z;}else {const spawn=Object.values(room.spawns)[0];if(spawn){p.x=spawn.x;p.z=spawn.z;}}
      p.y=0;p.vx=p.vz=p.vy=0;dlg=[];keys={};pressed={};banner=0;toast={t:0,s:''};
      snapCam();draw();this.overlay();
    } catch(e){this.error=e.message;throw e;}
  },
  srcRoom(){return this.source&&this.source.rooms.find(r=>r.id===this.roomId);},
  point(x,y){const w=s2w(x,y);return{x:Math.round(w.x/K*100)/100,y:Math.round((FY0+(w.y-FT)/K)*100)/100};},
  screen(x,y){return w2s(jx(x),FT+jz(y));},
  viewCenter(){return this.point(LW()/2,LH()*.62);},  // logical canvas size (render scale independent)
  // Every editable thing in the room: path into the room JSON, type, the point that moves, and its rectangle (level units).
  objects(){
    const r=this.srcRoom(),list=[];if(!r)return list;
    const add=(type,path,value,at,rect,extra)=>list.push({type,path,value,at,rect,label:value&&(value.id||value.label||value.name)||path.join('/'),...extra});
    for(const [k,v]of Object.entries(r.spawns||{}))add('spawn',['spawns',k],v,v,null,{label:k});
    (r.props||[]).forEach((v,i)=>{add('prop',['props',i],v,v.on_top?null:v.pos,null);if(v.footprint)add('footprint',['props',i,'footprint'],v.footprint,null,v.footprint,{label:(v.id||v.label||'prop')+' footprint',owner:['props',i]});});
    (r.npcs||[]).forEach((v,i)=>add('npc',['npcs',i],v,v.pos,null));
    (r.background||[]).forEach((v,i)=>{if(v.pos)add('background',['background',i],v,v.pos,null,{label:v.sprite||'background '+i});});
    (r.colliders||[]).forEach((v,i)=>add('collider',['colliders',i],v,null,{x:v.x,y:v.y,w:v.w,h:v.d},{keys:{w:'w',h:'d'}}));
    (r.exits||[]).forEach((v,i)=>add('exit',['exits',i],v,null,v.area||null));
    (r.triggers||[]).forEach((v,i)=>add('trigger',['triggers',i],v,null,v.area||null));
    (r.lighting?.sources||[]).forEach((v,i)=>{if(!v.at)return;let at=v.at;if(v.prop){const pr=(r.props||[]).find(q=>q.id===v.prop);if(!pr||!pr.pos)return;at={x:pr.pos.x+(v.at.x||0),y:pr.pos.y};}
      add('light',['lighting','sources',i],v,at,null,{relative:!!v.prop});});
    (r.encounters||[]).forEach((en,i)=>(en.waves||[]).forEach((w,j)=>(w.spawns||[]).forEach((s,k)=>{if(s.pos)add('enemy',['encounters',i,'waves',j,'spawns',k],s,s.pos,null,{label:(s.id||s.enemy_type)+' ('+en.id+')'});})));
    return list.filter(o=>this.layers[o.type]!==false);
  },
  // Screen-space box of the rendered sprite (props and NPCs), from the engine's built room objects.
  builtProp(v){return (room.props||[]).find(P=>P.jxp===v.pos?.x&&P.jyp===v.pos?.y&&P.label===v.label&&P.id===(v.id||null));},
  builtNpc(v,i){return (room.npcs||[]).find(n=>v.id&&n.id===v.id)||(room.npcs||[])[i];},
  spriteBox(o){
    if(o.type==='prop'){const P=this.builtProp(o.value);if(!P)return null;const sc=P.visualScale??1,w=Math.max(16,P.sw||P.m?.w||40)*sc,h=Math.max(16,P.sh||40)*sc;
      // Same base point the engine draws from (propBase / sy(zf, elev)), so depth_offset and on_top are honoured.
      const base=P.top||P.layer==='wall'?propBase(P):{x:P.cx,y:P.env?sy(P.zf,0):sy(P.zf,P.elev||0)-(P.m?.lift||0)};
      const a=w2s(base.x-w/2,base.y-h),c=w2s(base.x+w/2,base.y);return{x:a.x,y:a.y,w:c.x-a.x,h:c.y-a.y,key:P.zf+(P.sortOff||0)};}
    if(o.type==='npc'){const n=this.builtNpc(o.value,o.path[1]);if(!n)return null;const sc=n.visualScale??1,w=38*sc,h=70*sc,b=sy(n.z,n.y||0);
      const a=w2s(n.x-w/2,b-h),c=w2s(n.x+w/2,b);return{x:a.x,y:a.y,w:c.x-a.x,h:c.y-a.y,key:n.z+(n.sit?18:0)+(n.sortOff||0)};}
    if(o.type==='enemy'){const s=this.screen(o.at.x,o.at.y),z=V.zoom;return{x:s.x-14*z,y:s.y-50*z,w:28*z,h:50*z,key:jz(o.at.y)};}
    return null;
  },
  rectScreen(rect){const a=this.screen(rect.x,rect.y),b=this.screen(rect.x+rect.w,rect.y+rect.h);return{x:a.x,y:a.y,w:b.x-a.x,h:b.y-a.y};},
  handles(rect){const s=this.rectScreen(rect),mx=s.x+s.w/2,my=s.y+s.h/2;
    return{nw:[s.x,s.y],n:[mx,s.y],ne:[s.x+s.w,s.y],e:[s.x+s.w,my],se:[s.x+s.w,s.y+s.h],s:[mx,s.y+s.h],sw:[s.x,s.y+s.h],w:[s.x,my]};},
  same(a,b){return JSON.stringify(a)===JSON.stringify(b);},
  // Everything under a screen point, best first: handles of the selection, anchors, sprites (front first), rectangles (smallest first).
  hits(x,y){
    const out=[],objs=this.objects(),sel=this.selected;
    for(const o of objs)if(o.rect&&sel&&this.same(o.path,sel))for(const [h,[hx,hy]]of Object.entries(this.handles(o.rect)))if(Math.hypot(hx-x,hy-y)<=8)out.push({path:o.path,part:'resize',handle:h,type:o.type});
    const anchors=objs.filter(o=>o.at).map(o=>{const s=this.screen(o.at.x,o.at.y);return{o,d:Math.hypot(s.x-x,s.y-y)}}).filter(a=>a.d<=10).sort((a,b)=>a.d-b.d);
    for(const a of anchors)out.push({path:a.o.path,part:'move',type:a.o.type});
    const sprites=objs.map(o=>({o,b:this.spriteBox(o)})).filter(s=>s.b&&x>=s.b.x&&x<=s.b.x+s.b.w&&y>=s.b.y&&y<=s.b.y+s.b.h).sort((a,b)=>b.b.key-a.b.key);
    for(const s of sprites)out.push({path:s.o.path,part:'move',type:s.o.type});
    const rects=objs.filter(o=>o.rect).map(o=>({o,s:this.rectScreen(o.rect)})).filter(r=>x>=Math.min(r.s.x,r.s.x+r.s.w)&&x<=Math.max(r.s.x,r.s.x+r.s.w)&&y>=Math.min(r.s.y,r.s.y+r.s.h)&&y<=Math.max(r.s.y,r.s.y+r.s.h)).sort((a,b)=>Math.abs(a.s.w*a.s.h)-Math.abs(b.s.w*b.s.h));
    for(const r of rects)out.push({path:r.o.path,part:'move',type:r.o.type});
    const seen=new Set();return out.filter(h=>{const k=JSON.stringify(h.path)+h.part+(h.handle||'');if(seen.has(k))return false;seen.add(k);return true;});
  },
  hit(x,y){return this.hits(x,y)[0]?.path||null;},
  // Props and NPCs of this room in the order the engine paints them (back to front), in level units.
  drawOrder(){
    const r=this.srcRoom();if(!r)return[];const out=[];
    (r.props||[]).forEach((v,i)=>{const P=this.builtProp(v);if(P&&P.layer!=='wall')out.push({path:['props',i],label:v.id||v.label,key:(P.zf+(P.sortOff||0))/K+FY0,type:'prop'});});
    (r.npcs||[]).forEach((v,i)=>{const n=this.builtNpc(v,i);if(n)out.push({path:['npcs',i],label:v.id||v.name,key:(n.z+(n.sit?18:0)+(n.sortOff||0))/K+FY0,type:'npc'});});
    return out.sort((a,b)=>a.key-b.key);
  },
  overlay(){
    if(!this.source||this.playing||!this.guides)return;
    const r=this.srcRoom(),c=ctx;if(!r)return;
    c.save();c.setTransform(1,0,0,1,0,0);c.font='11px monospace';c.lineWidth=1;
    const box=(rect,color,dash,fill)=>{const s=this.rectScreen(rect);c.setLineDash(dash||[]);c.strokeStyle=color;c.strokeRect(s.x,s.y,s.w,s.h);if(fill){c.globalAlpha=.12;c.fillStyle=color;c.fillRect(s.x,s.y,s.w,s.h);c.globalAlpha=1;}c.setLineDash([]);};
    if(r.floor){c.globalAlpha=.6;box({x:0,y:r.floor.top,w:r.size.w,h:r.floor.bottom-r.floor.top},'#65ed9e',[2,4]);c.globalAlpha=1;}
    const sel=this.selected;
    for(const o of this.objects()){
      const active=sel&&this.same(o.path,sel),hov=this.hover&&this.same(o.path,this.hover),color=active?'#fff389':this.COLORS[o.type]||'#72d9ff';
      if(o.rect)box(o.rect,color,o.type==='trigger'?[5,3]:o.type==='exit'?[2,2]:null,o.type==='collider'||o.type==='trigger'||active);
      if(active||hov){const b=this.spriteBox(o);if(b){c.strokeStyle=active?'#fff389':'rgba(255,255,255,.6)';c.setLineDash([3,3]);c.strokeRect(b.x,b.y,b.w,b.h);c.setLineDash([]);}}
      if(active&&o.rect){c.fillStyle='#fff389';for(const [hx,hy]of Object.values(this.handles(o.rect)))c.fillRect(hx-4,hy-4,8,8);}
      const lab=o.at?this.screen(o.at.x,o.at.y):o.rect?this.screen(o.rect.x,o.rect.y):null;
      if(o.at){const s=lab;c.strokeStyle=color;c.beginPath();c.moveTo(s.x-6,s.y);c.lineTo(s.x+6,s.y);c.moveTo(s.x,s.y-6);c.lineTo(s.x,s.y+6);c.stroke();
        if(o.type==='light'){c.globalAlpha=.6;c.beginPath();const rr=(o.value.radius||40)*K*V.zoom;c.ellipse(s.x,s.y,rr,rr,0,0,Math.PI*2);c.stroke();c.globalAlpha=1;}}
      if(lab&&(active||hov||o.type!=='footprint')){c.fillStyle=color;c.fillText(o.label,lab.x+8,lab.y-7);}
    }
    const feet=w2s(p.x,sy(p.z,p.y));c.fillStyle='#ffd174';c.fillRect(feet.x-3,feet.y-3,6,6);c.restore();
  },
  play(value){this.playing=value;keys={};pressed={};if(!value){dlg=[];this.load(this.source,this.roomId,true);}cv.focus();},
};
const RE_CURSOR={nw:'nwse-resize',se:'nwse-resize',ne:'nesw-resize',sw:'nesw-resize',n:'ns-resize',s:'ns-resize',e:'ew-resize',w:'ew-resize'};
let reDown=false;
for(const type of ['pointerdown','pointermove','pointerup','pointercancel'])cv.addEventListener(type,event=>{
  const E=window.roomEditor;if(E.playing){cv.style.cursor='';return;}
  event.preventDefault();event.stopImmediatePropagation();
  const rect=cv.getBoundingClientRect(),x=(event.clientX-rect.left)*LW()/rect.width,y=(event.clientY-rect.top)*LH()/rect.height;
  if(type==='pointerdown'){cv.setPointerCapture(event.pointerId);reDown=true;}
  if(type==='pointerup'||type==='pointercancel')reDown=false;
  let hits=null;
  if(type==='pointerdown')hits=E.hits(x,y);
  else if(type==='pointermove'&&!reDown){const h=E.hits(x,y);const top=h[0];E.hover=top?top.path:null;cv.style.cursor=top?(top.part==='resize'?RE_CURSOR[top.handle]:'move'):'default';}
  parent.postMessage({roomEditor:true,type,x,y,world:E.point(x,y),hits,alt:event.altKey,shift:event.shiftKey},location.origin);
},true);
cv.addEventListener('wheel',event=>{const E=window.roomEditor;if(E.playing||!(event.altKey||event.ctrlKey))return;event.preventDefault();
  parent.postMessage({roomEditor:true,type:'wheel',deltaY:event.deltaY,alt:event.altKey,ctrl:event.ctrlKey},location.origin);},{passive:false,capture:true});
// Keep editor shortcuts working while the canvas owns keyboard focus.
document.addEventListener('keydown',event=>{
  if(window.roomEditor.playing||event.key==='Tab')return;
  event.preventDefault();event.stopImmediatePropagation();
  parent.postMessage({roomEditor:true,type:'keyboard',key:event.key,shiftKey:event.shiftKey,ctrlKey:event.ctrlKey,metaKey:event.metaKey,altKey:event.altKey},location.origin);
},true);
