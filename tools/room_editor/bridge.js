// Injected inside the engine closure by the localhost editor only. Never shipped.
// Talks to editor.js with postMessage. Coordinates sent to the editor are authored level units (room JSON).
// Everything drawn here is an editor overlay on the paused engine frame; none of it is ever written into a level.
window.roomEditor = {
  playing:false, selected:null, selectedList:[], hover:null, guides:true, source:null, roomId:null, error:null,
  layers:{prop:true,npc:true,spawn:true,collider:true,trigger:true,exit:true,light:true,enemy:true,footprint:true,background:true},
  locked:{},                       // type -> true: visible but not pickable
  box:null,                        // rubber band (screen px)
  guideLines:[],                   // [{axis:'x'|'y', v: level units}] alignment guides while dragging
  show:{labels:true,camera:false,safe:false,collision:false,reach:false,floor:true},
  previewFlags:[],                 // flags set for previewing conditional objects (state only, never saved)
  ref:null,                        // {key, kind, x, y, scale, measure} scale reference (editor only)
  REACH:window.__EDITOR_REACH||{},
  COLORS:{prop:'#72d9ff',npc:'#b99cff',spawn:'#8cff9e',collider:'#ff6b6b',trigger:'#ffcf5a',exit:'#5af0ff',light:'#ffe9a8',enemy:'#ff8bd0',footprint:'#ff9a4d',background:'#8aa0b4'},
  levelKey(id){return LEVEL_BY_ID[id]||(window.__EDITOR_LEVEL_KEYS||{})[id]||null;},
  // Renderer parity: the game builds some levels with per-room style options (LEVELS: buildLevel(L,{style:...})). The
  // preview records them at boot (server.py hook) and the editor passes the same options, so backdrops match the game.
  buildOpts(id){return (window.__editorBuildOpts||{})[id]||undefined;},
  load(level,roomId,keepHero=false){
    try {
      const previous=keepHero?{x:p.x,z:p.z}:null;
      const doc=JSON.parse(JSON.stringify(level));
      // painted paths stay repo-relative: the asset manager (AM) resolves them against the preview's /repo/ base
      const key=this.levelKey(doc.id);
      if(!key)throw Error('This level has no LEVELS entry in the engine yet (tools/proto_map.py + LEVELS). Finish its migration first.');
      const entry=LEVELS[key];
      entry.rooms=buildLevel(doc,this.buildOpts(doc.id));entry.start=roomId;entry.spawn=Object.keys(doc.rooms.find(r=>r.id===roomId).spawns||{})[0];
      this.source=level;this.roomId=roomId;this.error=null;
      HERO=doc.player.party[0];begin(key);
      for(const f of this.previewFlags)S.flags[f]=1;
      enter(roomId);
      if(previous){p.x=previous.x;p.z=previous.z;}else {const spawn=Object.values(room.spawns)[0];if(spawn){p.x=spawn.x;p.z=spawn.z;}}
      p.y=0;p.vx=p.vz=p.vy=0;dlg=[];keys={};pressed={};banner=0;toast={t:0,s:''};
      snapCam();draw();this.overlay();
    } catch(e){this.error=e.message;throw e;}
  },
  // Parity probe (tests): the room as the game itself builds it at boot vs. as the editor rebuilds it from the master.
  parity(levelId,roomId){
    const key=this.levelKey(levelId);if(!key)return{error:'no LEVELS key'};
    const strip=(o,d=0)=>{if(o==null||typeof o!=='object')return typeof o==='function'?undefined:o;if(d>4)return'…';
      if(o instanceof HTMLElement||o instanceof Image||(typeof HTMLCanvasElement!=='undefined'&&o instanceof HTMLCanvasElement))return'[img]';
      if(Array.isArray(o))return o.map(x=>strip(x,d+1));const r={};for(const k of Object.keys(o).sort()){const v=strip(o[k],d+1);if(v!==undefined)r[k]=v}return r};
    const game=window.__bootRooms&&window.__bootRooms[key];
    const ed=buildLevel(JSON.parse(JSON.stringify(this.source)),this.buildOpts(levelId));
    return{game:game&&game[roomId]?JSON.stringify(strip(game[roomId])):null,editor:JSON.stringify(strip(ed[roomId])),opts:this.buildOpts(levelId)||null};
  },
  // Pixel parity probe (tests): draw a room from the game's boot build and from the editor's rebuild with the same
  // state, seeded randomness and no overlays; identical data URLs mean identical pixels.
  parityPixels(levelId,roomId){
    const key=this.levelKey(levelId),g=this.guides,ref=this.ref,R=Math.random;this.guides=false;this.ref=null;
    const shot=rooms=>{let s=1;Math.random=()=>((s=(s*16807)%2147483647)/2147483647);LEVELS[key].rooms=rooms;begin(key);enter(roomId);
      const sp=Object.values(room.spawns)[0];if(sp){p.x=sp.x;p.z=sp.z;}p.y=0;p.vx=p.vz=p.vy=0;dlg=[];snapCam();draw();return cv.toDataURL('image/png');};
    try{const a=shot(window.__bootRooms[key]),b=shot(buildLevel(JSON.parse(JSON.stringify(this.source)),this.buildOpts(levelId)));return{same:a===b,len:a.length};}
    finally{Math.random=R;this.guides=g;this.ref=ref;this.load(this.source,this.roomId,true);}
  },
  srcRoom(){return this.source&&this.source.rooms.find(r=>r.id===this.roomId);},
  point(x,y){const w=s2w(x,y);return{x:Math.round(w.x/K*100)/100,y:Math.round((FY0+(w.y-FT)/K)*100)/100};},
  screen(x,y){return w2s(jx(x),FT+jz(y));},
  viewCenter(){return this.point(LW()/2,LH()*.62);},  // logical canvas size (render scale independent)
  pxPerUnit(){return K*V.zoom;},
  // Every editable thing in the room: path into the room JSON, type, the point that moves, and its rectangle (level units).
  allObjects(){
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
    return list;
  },
  objects(){return this.allObjects().filter(o=>this.layers[o.type]!==false);},
  pickable(){return this.objects().filter(o=>!this.locked[o.type]);},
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
  // One screen box per object (sprite, rectangle or anchor) for box selection and outlines.
  bounds(o){const b=this.spriteBox(o);if(b)return b;if(o.rect){const s=this.rectScreen(o.rect);return{x:Math.min(s.x,s.x+s.w),y:Math.min(s.y,s.y+s.h),w:Math.abs(s.w),h:Math.abs(s.h)};}
    if(o.at){const s=this.screen(o.at.x,o.at.y);return{x:s.x-5,y:s.y-5,w:10,h:10};}return null;},
  inBox(b){const B=this.box;if(!B)return[];const x0=Math.min(B.x0,B.x1),x1=Math.max(B.x0,B.x1),y0=Math.min(B.y0,B.y1),y1=Math.max(B.y0,B.y1);
    return this.pickable().filter(o=>o.type!=='footprint').filter(o=>{const b=this.bounds(o);return b&&b.x<x1&&b.x+b.w>x0&&b.y<y1&&b.y+b.h>y0;}).map(o=>o.path);},
  rectScreen(rect){const a=this.screen(rect.x,rect.y),b=this.screen(rect.x+rect.w,rect.y+rect.h);return{x:a.x,y:a.y,w:b.x-a.x,h:b.y-a.y};},
  handles(rect){const s=this.rectScreen(rect),mx=s.x+s.w/2,my=s.y+s.h/2;
    return{nw:[s.x,s.y],n:[mx,s.y],ne:[s.x+s.w,s.y],e:[s.x+s.w,my],se:[s.x+s.w,s.y+s.h],s:[mx,s.y+s.h],sw:[s.x,s.y+s.h],w:[s.x,my]};},
  same(a,b){return JSON.stringify(a)===JSON.stringify(b);},
  isSelected(path){return this.selectedList.some(s=>this.same(s,path))||(this.selected&&this.same(this.selected,path));},
  // Everything under a screen point, best first: handles of the selection, anchors, sprites (front first), rectangles (smallest first).
  hits(x,y){
    const out=[],objs=this.pickable(),sel=this.selected;
    if(this.ref&&this.ref.visible){const s=this.screen(this.ref.x,this.ref.y);if(Math.hypot(s.x-x,s.y-y)<=10)out.push({path:['__ref'],part:'ref',type:'ref'});}
    for(const o of objs)if(o.rect&&sel&&this.same(o.path,sel)&&this.selectedList.length<=1)for(const [h,[hx,hy]]of Object.entries(this.handles(o.rect)))if(Math.hypot(hx-x,hy-y)<=8)out.push({path:o.path,part:'resize',handle:h,type:o.type});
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
  // ---------- scale reference: a real character drawn by the engine's own sprites at the room's scale ----------
  refChoices(){
    const out=[];for(const k of ['evan','alex','alex_tank_top'])if(SPR[k]&&SPR[k].idle0)out.push({key:k,kind:'hero',label:k==='alex_tank_top'?'Alex (tank top)':k[0].toUpperCase()+k.slice(1)});
    for(const k of Object.keys(NSH).sort()){const m=META[k];if(m&&m.anims&&(m.anims.idle||m.anims.walk))out.push({key:k,kind:'npc',label:k});}
    return out;
  },
  refNpc(key){
    this._refCache=this._refCache||{};if(this._refCache[key])return this._refCache[key];
    const L={id:'__editor_scale_ref',rooms:[{id:'r',size:{w:400,h:360},floor:{top:190,bottom:340},spawns:{s:{x:10,y:250}},npcs:[{id:'__ref',character:key,pos:{x:200,y:250},facing:'right',anim:'idle'}]}]};
    const n=buildLevel(L).r.npcs[0];return this._refCache[key]=n;
  },
  refFrame(){const R=this.ref;if(!R)return null;
    if(R.kind==='hero'){const S_=SPR[R.key];const f=S_&&(S_.idle0||S_[Object.keys(S_)[0]]);const m=META[R.key]||META.alex;return f?{im:f[0],ax:m.ax,ay:m.ay,scale:(this.srcRoom()?.hero_scale??1)*(R.scale||1)}:null;}
    const n=this.refNpc(R.key);const im=n&&n.sheet?npcSheetFrame(n,false):null;const m=n&&META[n.sheet];return im?{im,ax:m?m.ax:AX,ay:m?m.ay:AY,scale:(n.visualScale??1)*(R.scale||1)}:null;},
  // Opaque extent of the reference frame in level units (width, height), measured from its pixels.
  refMeasure(){const f=this.refFrame();if(!f)return null;const im=f.im,res=im.res||1;
    const key=(this.ref.key)+'|'+im.width+'x'+im.height;this._measure=this._measure||{};
    if(!this._measure[key]){const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const g=c.getContext('2d');g.drawImage(im,0,0);
      const d=g.getImageData(0,0,c.width,c.height).data;let x0=c.width,y0=c.height,x1=-1,y1=-1;
      for(let y=0;y<c.height;y++)for(let x=0;x<c.width;x++)if(d[(y*c.width+x)*4+3]>16){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
      this._measure[key]=x1<0?null:{x0,y0,x1,y1};}
    const b=this._measure[key];if(!b)return null;const s=f.scale/res;
    return{w:(b.x1-b.x0+1)*s/K,h:(b.y1-b.y0+1)*s/K,top:(f.ay*res-b.y0)*s/K,left:(f.ax*res-b.x0)*s/K,px:{w:(b.x1-b.x0+1)*s*V.zoom,h:(b.y1-b.y0+1)*s*V.zoom}};},
  drawRef(c){const R=this.ref;if(!R||!R.visible)return;const f=this.refFrame();const s=this.screen(R.x,R.y);
    if(f){c.save();c.setTransform(V.zoom,0,0,V.zoom,V.ox,V.oy);const x=jx(R.x),y=FT+jz(R.y);c.globalAlpha=R.alpha??.85;
      c.translate(x,y);c.scale(f.scale,f.scale);if(R.face<0)c.scale(-1,1);c.drawImage(f.im,-f.ax,-f.ay);c.restore();}
    c.strokeStyle='#ff5fd2';c.lineWidth=1.5;c.beginPath();c.moveTo(s.x-8,s.y);c.lineTo(s.x+8,s.y);c.moveTo(s.x,s.y-8);c.lineTo(s.x,s.y+8);c.stroke();
    const m=this.refMeasure();if(m&&R.measure!==false){const u=this.pxPerUnit(),top=s.y-m.top*u,left=s.x-m.left*u;
      c.setLineDash([4,3]);c.strokeRect(left,top,m.w*u,m.h*u);c.setLineDash([]);c.fillStyle='#ff5fd2';c.font='11px monospace';
      c.fillText(`${R.key}: ${m.h.toFixed(1)} u tall × ${m.w.toFixed(1)} u wide`,left,top-14);c.fillText(`(${Math.round(m.px.h)} px on this view, zoom ${V.zoom.toFixed(2)})`,left,top-3);}
    c.fillStyle='#ff5fd2';c.font='10px monospace';c.fillText('scale reference · not saved',s.x+10,s.y+12);
  },
  // ---------- overlays ----------
  drawCollision(c,box){for(const b of room.blocks||[]){const a=w2s(b.x,FT+b.z),e=w2s(b.x+b.w,FT+b.z+b.d);c.globalAlpha=.25;c.fillStyle='#ff3b3b';c.fillRect(a.x,a.y,e.x-a.x,e.y-a.y);c.globalAlpha=1;c.strokeStyle='#ff6b6b';c.strokeRect(a.x,a.y,e.x-a.x,e.y-a.y);
      const top=w2s(b.x,FT+b.z-(b.h||0));c.globalAlpha=.35;c.setLineDash([2,3]);c.strokeRect(a.x,top.y,e.x-a.x,a.y-top.y);c.setLineDash([]);c.globalAlpha=1;}},
  drawReach(c){const R=this.REACH||{},z=V.zoom;
    if(R.npc)for(const n of room.npcs||[]){const dx=R.npc[0],dz=n.sit?R.npc[1]:R.npc[2],a=w2s(n.x-dx,FT+n.z-dz),b=w2s(n.x+dx,FT+n.z+dz);c.strokeStyle='#c7a6ff';c.setLineDash([6,3]);c.strokeRect(a.x,a.y,b.x-a.x,b.y-a.y);c.setLineDash([]);}
    if(R.thing)for(const o of room.things||[]){const dz=o.z<20?R.thing[1]:R.thing[2],a=w2s(o.x-R.thing[0],FT+o.z-dz),b=w2s(o.x+R.thing[0],FT+o.z+dz);c.strokeStyle='#9cf';c.setLineDash([6,3]);c.strokeRect(a.x,a.y,b.x-a.x,b.y-a.y);c.setLineDash([]);}
    if(R.utility)for(const P of room.props||[]){if(!(P.examine||P.steal||P.repair||P.arcane||P.telekinesis||P.strength))continue;const s=w2s(P.cx,FT+P.zf);c.strokeStyle='#ffd166';c.setLineDash([2,4]);c.beginPath();c.ellipse(s.x,s.y,R.utility*K*z,R.utility*K*z*.35,0,0,Math.PI*2);c.stroke();c.setLineDash([]);}
    for(const t of this.srcRoom()?.triggers||[])if(t.on==='interact'&&t.area){const s=this.rectScreen(t.area);c.fillStyle='rgba(255,207,90,.18)';c.fillRect(s.x,s.y,s.w,s.h);}
  },
  drawCamera(c){const W_=LW(),H_=LH();c.strokeStyle='#ffffff';c.globalAlpha=.8;c.strokeRect(1,1,W_-2,H_-2);
    if(this.show.safe){c.setLineDash([8,4]);c.strokeStyle='#7fffd4';c.strokeRect(W_*.05,H_*.05,W_*.9,H_*.9);c.strokeStyle='#ffa07a';c.strokeRect(W_*.1,H_*.1,W_*.8,H_*.8);c.setLineDash([]);
      c.fillStyle='#7fffd4';c.font='10px monospace';c.fillText('action safe 90%',W_*.05+4,H_*.05+12);c.fillStyle='#ffa07a';c.fillText('title safe 80%',W_*.1+4,H_*.1+12);}
    const C=room.camCfg;if(C&&C.b){const a=w2s(C.b.x0,C.b.y0),b=w2s(C.b.x1,C.b.y1);c.strokeStyle='#ffe066';c.setLineDash([10,5]);c.strokeRect(a.x,a.y,b.x-a.x,b.y-a.y);c.setLineDash([]);c.fillStyle='#ffe066';c.font='10px monospace';c.fillText(`camera bounds · zoom ${C.zoom}`,a.x+4,a.y+12);}
    c.globalAlpha=1;},
  outline(c,b,primary){const k=Math.min(10,b.w/3,b.h/3);c.strokeStyle=primary?'#fff389':'#ffd84d';c.lineWidth=primary?2:1.5;
    const L=(x1,y1,x2,y2)=>{c.beginPath();c.moveTo(x1,y1);c.lineTo(x2,y2);c.stroke();};
    L(b.x,b.y,b.x+k,b.y);L(b.x,b.y,b.x,b.y+k);L(b.x+b.w,b.y,b.x+b.w-k,b.y);L(b.x+b.w,b.y,b.x+b.w,b.y+k);
    L(b.x,b.y+b.h,b.x+k,b.y+b.h);L(b.x,b.y+b.h,b.x,b.y+b.h-k);L(b.x+b.w,b.y+b.h,b.x+b.w-k,b.y+b.h);L(b.x+b.w,b.y+b.h,b.x+b.w,b.y+b.h-k);
    c.globalAlpha=.35;c.setLineDash([3,3]);c.strokeRect(b.x,b.y,b.w,b.h);c.setLineDash([]);c.globalAlpha=1;c.lineWidth=1;},
  overlay(){
    if(!this.source||this.playing)return;
    const r=this.srcRoom(),c=ctx;if(!r)return;
    c.save();c.setTransform(1,0,0,1,0,0);c.font='11px monospace';c.lineWidth=1;
    if(this.show.camera||this.show.safe)this.drawCamera(c);
    if(this.show.collision)this.drawCollision(c);
    if(this.show.reach)this.drawReach(c);
    if(this.guides){
    const box=(rect,color,dash,fill)=>{const s=this.rectScreen(rect);c.setLineDash(dash||[]);c.strokeStyle=color;c.strokeRect(s.x,s.y,s.w,s.h);if(fill){c.globalAlpha=.12;c.fillStyle=color;c.fillRect(s.x,s.y,s.w,s.h);c.globalAlpha=1;}c.setLineDash([]);};
    if(r.floor&&this.show.floor){c.globalAlpha=.6;box({x:0,y:r.floor.top,w:r.size.w,h:r.floor.bottom-r.floor.top},'#65ed9e',[2,4]);c.globalAlpha=1;}
    const sel=this.selected;
    for(const o of this.objects()){
      const active=this.isSelected(o.path),primary=sel&&this.same(o.path,sel),hov=this.hover&&this.same(o.path,this.hover),color=active?'#fff389':this.COLORS[o.type]||'#72d9ff';
      if(this.locked[o.type])c.globalAlpha=.45;
      if(o.rect)box(o.rect,color,o.type==='trigger'?[5,3]:o.type==='exit'?[2,2]:null,o.type==='collider'||o.type==='trigger'||active);
      if(active){const b=this.bounds(o);if(b)this.outline(c,b,primary);}
      else if(hov){const b=this.spriteBox(o);if(b){c.strokeStyle='rgba(255,255,255,.6)';c.setLineDash([3,3]);c.strokeRect(b.x,b.y,b.w,b.h);c.setLineDash([]);}}
      if(primary&&o.rect&&this.selectedList.length<=1){c.fillStyle='#fff389';for(const [hx,hy]of Object.values(this.handles(o.rect)))c.fillRect(hx-4,hy-4,8,8);}
      const lab=o.at?this.screen(o.at.x,o.at.y):o.rect?this.screen(o.rect.x,o.rect.y):null;
      if(o.at){const s=lab;c.strokeStyle=color;c.beginPath();c.moveTo(s.x-6,s.y);c.lineTo(s.x+6,s.y);c.moveTo(s.x,s.y-6);c.lineTo(s.x,s.y+6);c.stroke();
        if(o.type==='light'){c.globalAlpha=.6;c.beginPath();const rr=(o.value.radius||40)*K*V.zoom;c.ellipse(s.x,s.y,rr,rr,0,0,Math.PI*2);c.stroke();c.globalAlpha=1;}}
      if(lab&&this.show.labels&&(active||hov||o.type!=='footprint')){c.fillStyle=color;c.fillText(o.label+(this.locked[o.type]?' 🔒':''),lab.x+8,lab.y-7);}
      c.globalAlpha=1;
    }
    const feet=w2s(p.x,sy(p.z,p.y));c.fillStyle='#ffd174';c.fillRect(feet.x-3,feet.y-3,6,6);
    }
    for(const g of this.guideLines){c.strokeStyle='#ff4fd8';c.setLineDash([6,4]);c.beginPath();
      if(g.axis==='x'){const a=this.screen(g.v,r.floor?.top??190),b=this.screen(g.v,r.floor?.bottom??340);c.moveTo(a.x,0);c.lineTo(b.x,LH());}
      else{const a=this.screen(0,g.v),b=this.screen(r.size.w,g.v);c.moveTo(a.x,a.y);c.lineTo(b.x,b.y);}c.stroke();c.setLineDash([]);}
    if(this.box){const B=this.box;c.fillStyle='rgba(120,200,255,.12)';c.strokeStyle='#8fd3ff';c.setLineDash([4,3]);c.fillRect(Math.min(B.x0,B.x1),Math.min(B.y0,B.y1),Math.abs(B.x1-B.x0),Math.abs(B.y1-B.y0));c.strokeRect(Math.min(B.x0,B.x1),Math.min(B.y0,B.y1),Math.abs(B.x1-B.x0),Math.abs(B.y1-B.y0));c.setLineDash([]);}
    this.drawRef(c);
    this.drawStage(c);
    this.drawExplore(c);
    c.restore();
  },
  // Annotated capture for the AI context export: ids on every object, guides on, no hover.
  annotate(){const g=this.guides,l=this.show.labels,h=this.hover;this.guides=true;this.show.labels=true;this.hover=null;
    try{draw();this.overlay();return cv.toDataURL('image/png');}finally{this.guides=g;this.show.labels=l;this.hover=h;draw();this.overlay();}},
  play(value){this.playing=value;keys={};pressed={};if(!value){dlg=[];this.load(this.source,this.roomId,true);}cv.focus();},
  // ---- Cinematic Director (modules/cinematics.js). Playback runs the ENGINE's cinematic runtime on the data compiled by
  // tools/cinefx.py (the build's compiler) in preview mode: persistent effects and outcomes are listed, never applied.
  stage:null,   // {markers:{name:{x,y,h,face,zoom,frame_y}}, paths:[[{x,y}]], shots:[{x,y,h,zoom,frame_y,label}], actors:[key], drag:null, sel:null}
  redraw(){draw();this.overlay();},
  peek(expr){return eval(expr);},   // tests and the Director read engine state through the closure (localhost editor only; never shipped)
  cineLoad(id,J){CINE[id]=J;},
  cinePlay(id,J,o){o=o||{};CINE[id]=J;if(S.cine)endCine('abort');this.load(this.source,this.roomId,false);this.playing=false;
    const ok=cinePreview(id,{auto:!!o.auto,choices:o.choices||[]});if(ok){this.playing=!o.paused;draw();}cv.focus();return this.cineState();},
  cinePause(v){this.playing=!v&&!!S.cine;if(this.playing)cv.focus();return this.cineState();},
  cineStepFrames(n){for(let i=0;i<(n||1)&&S.cine;i++)step(1/60);draw();return this.cineState();},
  cineSeekTo(id,J,target,o){CINE[id]=J;this.playing=false;if(S.cine)endCine('abort');this.load(this.source,this.roomId,false);const r=cineSeek(id,target,{choices:(o&&o.choices)||[]});
    if(o&&o.extra>0)for(let i=0;i<Math.round(o.extra*60)&&S.cine;i++)step(1/60);draw();return{...r,state:this.cineState()};},
  cineStop(){if(S.cine)endCine('abort');this.playing=false;this.load(this.source,this.roomId,false);draw();this.overlay();return this.cineState();},
  cineState(){const C=S&&S.cine,P=S&&S.preview;return{running:!!C,id:C&&C.id,clock:C?C.clock:null,marks:C?{...C.marks}:(CPREV&&CPREV.marks)||{},phase:C&&C.phase,
    talk:!!(C&&C.talk),block:!!(C&&C.block),line:dlg[0]?{who:dlg[0].who,s:dlg[0].s,node:dlg[0].node,choices:dlg[0].ch?dlg[0].ch.map(c=>c[0]):null}:null,
    playing:this.playing,diag:CDIAG.slice(-30),suppressed:(P&&P.suppressed)||(CPREV&&CPREV.suppressed)||[],camera:camShot?{x:camShot.x,y:camShot.y,zoom:camShot.zoom}:null,
    actors:C?Object.fromEntries(Object.entries(C.actors).map(([k,a])=>{const o=cineObj(a);return[k,o?{x:+(o.x/K).toFixed(2),y:+(o.z/K+FY0).toFixed(2),h:+((o.y||0)/K).toFixed(2),pose:a.pose,face:(a.face??o.face)}:null]})):null};},
  stageHit(x,y){const G=this.stage;if(!G)return null;let best=null,bd=10;for(const[n,m]of Object.entries(G.markers||{})){const s=this.screen(m.x,m.y-(m.h||0));const d=Math.hypot(s.x-x,s.y-y);if(d<bd){bd=d;best=n;}}return best;},
  drawStage(c){const G=this.stage;if(!G)return;c.save();c.font='11px monospace';
    for(const sh of G.shots||[]){const z=sh.zoom||(room.camCfg?room.camCfg.zoom:1),vp=camViewport(),w=vp.vw/z/K,h=vp.vh/z/K,cx=sh.x,cy=sh.y-(sh.h??0),fy=sh.frame_y??.5;   // camera framing (logical view at the shot zoom)
      const a=this.screen(cx-w/2,cy-h*fy),b=this.screen(cx+w/2,cy+h*(1-fy));c.strokeStyle=sh.sel?'#fff389':'rgba(255,255,255,.55)';c.setLineDash([8,4]);c.strokeRect(a.x,a.y,b.x-a.x,b.y-a.y);c.setLineDash([]);c.fillStyle=c.strokeStyle;c.fillText((sh.label||'shot')+' ×'+z,a.x+4,a.y+12);}
    for(const path of G.paths||[]){if(path.length<2)continue;c.strokeStyle='#8be2da';c.lineWidth=1.5;c.setLineDash([4,3]);c.beginPath();path.forEach((q,i)=>{const s=this.screen(q.x,q.y);i?c.lineTo(s.x,s.y):c.moveTo(s.x,s.y);});c.stroke();c.setLineDash([]);
      for(const q of path){const s=this.screen(q.x,q.y);c.fillStyle='#8be2da';c.fillRect(s.x-2,s.y-2,4,4);}c.lineWidth=1;}
    for(const[n,m]of Object.entries(G.markers||{})){const s=this.screen(m.x,m.y),top=this.screen(m.x,m.y-(m.h||0)),sel=G.sel===n;c.strokeStyle=sel?'#fff389':'#ff9ad5';
      c.beginPath();c.arc(top.x,top.y,6,0,7);c.stroke();if(m.h){c.setLineDash([2,2]);c.beginPath();c.moveTo(s.x,s.y);c.lineTo(top.x,top.y);c.stroke();c.setLineDash([]);}
      if(m.face){c.beginPath();const d=m.face==='left'?-1:1;c.moveTo(top.x+d*8,top.y);c.lineTo(top.x+d*16,top.y);c.stroke();}
      c.fillStyle=c.strokeStyle;c.fillText(n,top.x+9,top.y-8);}
    // draw order: actors sorted by depth (the engine draws farther depth first)
    const npcs=room.npcs||[],ord=[{k:'hero',z:p.z,x:p.x},...npcs.filter(n=>(G.actors||[]).includes(n.id)).map(n=>({k:n.id,z:n.z,x:n.x}))].sort((a,b)=>a.z-b.z);
    ord.forEach((o,i)=>{const s=w2s(o.x,FT+o.z);c.fillStyle='#ffd174';c.fillText('#'+(i+1)+' '+o.k,s.x-14,s.y+16);});
    c.restore();},
  // ---- Advanced playtest (modules/playtest.js; Phase 6C). A configured start state on a fresh load of the room. S.debug
  // marks the session: saveGame refuses, optional invulnerability / resource top-ups, event and condition logs. Nothing
  // is written to a save or to content; stopping reloads the room and drops S.debug.
  pt:null,
  playtest(cfg){cfg=cfg||{};this.playtestStop(true);if(S.cine)endCine('abort');
    if(cfg.room&&this.source.rooms.some(r=>r.id===cfg.room))this.roomId=cfg.room;
    this.load(this.source,this.roomId,false);
    const sp=cfg.spawn&&room.spawns[cfg.spawn];if(sp){p.x=sp.x;p.z=sp.z;}
    this.dlgApplyState(cfg);if(cfg.hp!=null)p.hp=+cfg.hp;if(cfg.equip)for(const[id,eq]of Object.entries(cfg.equip))if(S.chars[id])S.chars[id].equip={...(S.chars[id].equip||{}),...eq};
    S.debug={invuln:!!cfg.invulnerable,topup:!!cfg.unlimited_resources,events:[],conds:[],name:cfg.name||null,
      utilities:Array.isArray(cfg.utilities)?cfg.utilities.slice():null,   // Phase 7A: force utility unlocks ('telepathy' or 'evan:telepathy'); flags untouched
      encounters:cfg.encounter_state&&typeof cfg.encounter_state==='object'?{...cfg.encounter_state}:null};   // Phase 7A: {enc key: state} inspection overrides
    if(cfg.wallet&&typeof WalletFX!=='undefined')S.wallet=WalletFX.norm({...S.wallet,...cfg.wallet},RULES);
    const P=this.pt={cfg,origCond:cond,origHook:evHook};
    if(cfg.condition_log){let depth=0;cond=function(c){depth++;try{const r=P.origCond(c);if(depth===1&&S.debug){S.debug.conds.push({t:+t.toFixed(2),c:JSON.stringify(c).slice(0,160),r:!!r});if(S.debug.conds.length>300)S.debug.conds.shift();}return r;}finally{depth--;}};}
    if(cfg.event_log!==false){evHook=function(type,data){if(S.debug){S.debug.events.push({t:+t.toFixed(2),type,data:JSON.stringify(data||{}).slice(0,160)});if(S.debug.events.length>300)S.debug.events.shift();}return P.origHook(type,data);};}
    if(cfg.encounter){runEffects([{start_encounter:cfg.encounter}]);}
    if(cfg.overlays)for(const k of cfg.overlays)this.show[k]=true;
    this.playing=true;keys={};pressed={};snapCam();cv.focus();return this.playtestState();},
  playtestTick(){const D=S.debug;if(!D||!D.topup)return;for(const id of S.party){const c=S.chars[id];if(!c)continue;if(isWarlock(id))c.sanity=CHARS[id].max_sanity??SAN.max;if(c.mana!=null)c.mana=CHARS[id].max_mana||c.mana;}},
  playtestState(){const D=S.debug;return{running:!!D,name:D&&D.name,hero:HERO,party:[...S.party],room:rk,flags:Object.keys(S.flags).sort(),inventory:S.inv.map(i=>i.id),marks:S.marks,hp:Math.round(p.hp),
    wallet:S.wallet?{...S.wallet}:null,followers:(S.followers||[]).map(f=>({id:f.id,state:f.state,room:f.room})),encounters:typeof EncounterFX!=='undefined'?EncounterFX.list(ROOMS,encHost()):[],
    quests:typeof QuestFX!=='undefined'?QuestFX.summary(questHost()).map(q=>({id:q.id,state:q.state})):[],events:D?D.events.slice(-40):[],conds:D?D.conds.slice(-40):[],invuln:!!(D&&D.invuln)};},
  // Phase 7C: a diagnostic package of the live preview (design/rules/diagnostics.md); the panel posts it to /api/diagnostic
  exportDiagnostic(note){return typeof exportDiagnostic==='function'?exportDiagnostic(note||'Studio'):null},
  playtestStop(quiet){const P=this.pt;if(P){cond=P.origCond;evHook=P.origHook;}this.pt=null;if(S)delete S.debug;if(!quiet){this.playing=false;this.load(this.source,this.roomId,false);}return{running:false};},
  // ---- Exploration overlay (modules/world.js; Phase 6B): interaction points, what they need, mandatory vs optional.
  explore:null,   // {points:[{room,kind,id,pos,needs,sets,gives,mandatory,reward,if}], sel}
  drawExplore(c){const X=this.explore;if(!X)return;c.save();c.font='11px monospace';
    for(const q of X.points||[]){if(q.room!==this.roomId||!q.pos)continue;const s=this.screen(q.pos.x,q.pos.y);
      c.fillStyle=q.mandatory?'#ff6b6b':q.reward?'#ffd174':'#8be2da';c.strokeStyle='#0d1219';c.lineWidth=2;
      c.beginPath();if(q.mandatory){c.moveTo(s.x,s.y-9);c.lineTo(s.x+8,s.y);c.lineTo(s.x,s.y+9);c.lineTo(s.x-8,s.y);c.closePath();}else c.arc(s.x,s.y,7,0,7);c.stroke();c.fill();
      const label=`${q.kind}${q.needs&&q.needs.length?' ['+q.needs.join('/')+']':''}${q.if?' (if)':''}${q.gives&&q.gives.length?' → '+q.gives.join(','):''}`;
      c.strokeText(label,s.x+10,s.y-6);c.fillText(label,s.x+10,s.y-6);}
    c.restore();},
  // ---- Dialogue editor (modules/dialogue.js; Phase 6A; design/rules/narrative.md). The ENGINE's own dialogue runtime
  // (regDialogue, talkTree, enterNode, dlgInput), conditions (cond) and effects (runEffects, sandbox mode) run the draft.
  // The configured state is applied to a fresh load of the room and thrown away on stop (the room reloads); saves are
  // refused while S.preview is set. Explanations evaluate every condition leaf with the engine's own cond().
  dlgP:null,
  dlgExplain(c){if(!c)return{ok:true,why:'no condition'};const[k,v]=Object.entries(c)[0];
    if(k==='all'||k==='any'){const ch=v.map(x=>this.dlgExplain(x)),n=ch.filter(x=>x.ok).length;return{ok:k==='all'?n===ch.length:n>0,why:k+': '+n+'/'+ch.length+' true',children:ch,cond:{[k]:'…'}};}
    if(k==='not'){const x=this.dlgExplain(v);return{ok:!x.ok,why:'not: inner is '+(x.ok?'true':'false'),children:[x],cond:{not:'…'}};}
    const ok=!!cond(c);let why;const inv=id=>S.inv.some(i=>i.id===id);
    if(k==='flag'||k==='not_flag')why='flag '+v+' is '+(S.flags[v]?'set':'not set');
    else if(k==='has_item'||k==='not_item')why=v+(inv(v)?' in':' not in')+' inventory';
    else if(k==='marks_gte')why='marks '+S.marks+' (needs ≥ '+v+')';else if(k==='marks_lt')why='marks '+S.marks+' (needs < '+v+')';
    else if(k==='in_party')why='party is '+(S.party.join(', ')||'(empty)');
    else if(k==='inventory_empty')why='inventory has '+S.inv.length+' item(s)';
    else if(k==='sanity_lte')why=isWarlock(HERO)?HERO+' Sanity '+Math.round(CH().sanity)+' (needs ≤ '+v+')':HERO+' is not a warlock';
    else if((k==='quest'||k==='objective')&&typeof QuestFX!=='undefined')why=QuestFX.explain(k,v,questHost());
    else why='the engine evaluates '+k+' (unknown keys pass)';
    return{ok,why,cond:c};},
  dlgApplyState(cfg){cfg=cfg||{};
    if(cfg.party&&cfg.party.length){S.party=cfg.party.filter(id=>CHARS[id]);for(const id of S.party)if(!S.chars[id])S.chars[id]=newChar(id);}
    if(cfg.hero&&CHARS[cfg.hero]){if(!S.party.includes(cfg.hero))S.party.unshift(cfg.hero);if(!S.chars[cfg.hero])S.chars[cfg.hero]=newChar(cfg.hero);HERO=cfg.hero;}
    if(cfg.flags)for(const f of cfg.flags)S.flags[f]=1;
    if(cfg.clear_flags)for(const f of cfg.clear_flags)delete S.flags[f];
    if(cfg.inventory)S.inv=cfg.inventory.map(i=>{const id=typeof i==='string'?i:i.id,it=ITEMS[id]||{};return{id,name:it.name||id,desc:it.description||'',...(typeof i==='object'?i:{})};});
    if(cfg.marks!=null)S.marks=+cfg.marks||0;
    if(cfg.sanity)for(const[id,v]of Object.entries(cfg.sanity))if(S.chars[id]&&isWarlock(id))S.chars[id].sanity=+v;
    if(cfg.abilities)for(const[id,list]of Object.entries(cfg.abilities))if(S.chars[id])for(const a of list)learn(id,a,'story');
    if(cfg.quests&&typeof QuestFX!=='undefined')for(const[q,st]of Object.entries(cfg.quests))QuestFX.force(q,st,questHost());
    syncStoryGrants();},
  dlgStart(J,cfg){if(S.cine)endCine('abort');this.load(this.source,this.roomId,false);this.playing=false;dlg=[];
    const key='dlg_'+J.id;this.dlgP={id:J.id,J,key,prevTree:TREES[key],visited:[],cfg:cfg||{}};
    this.dlgApplyState(cfg);const start={flags:{...S.flags},inv:S.inv.map(i=>i.id),marks:S.marks};this.dlgP.start=start;
    regDialogue(J);S.preview={sandbox:true,dialogue:J.id,suppressed:[],applied:[],diag:[]};
    const entry=(J.entry||[]).map((e,i)=>({i,node:e.node,if:e.if||null,explain:this.dlgExplain(e.if)}));const chosen=entry.find(e=>e.explain.ok);
    for(const e of entry)e.chosen=e===chosen;this.dlgP.entry=entry;
    if(!chosen){S.preview=null;return this.dlgState('no entry rule passes: the NPC would have nothing to say');}
    talkTree(key);this.dlgTrack();draw();return this.dlgState();},
  dlgTrack(){const d=dlg[0],P=this.dlgP;if(d&&d.node&&P&&(!P.visited.length||P.visited[P.visited.length-1]!==d.node))P.visited.push(d.node);},
  dlgAdvance(){if(!dlg.length)return this.dlgState();pressed={use:true};dlgInput();pressed={};this.dlgTrack();draw();return this.dlgState();},
  dlgChoose(i){const d=dlg[0];if(!d||!d.ch)return this.dlgState('no choice is open');pressed={pick:i};dlgInput();pressed={};this.dlgTrack();draw();return this.dlgState();},
  dlgState(note){const P=this.dlgP,d=dlg[0];if(!P)return{running:false};const J=P.J;
    let choices=null;if(d&&d.ch&&d.tree==='dlg_'+J.id){const nd=J.nodes[d.node]||{};choices=(nd.choices||[]).map((c,i)=>({i,text:c.text,next:c.next,if:c.if||null,explain:this.dlgExplain(c.if)}));
      const shown=d.ch.map(c=>c[0]);let k=0;for(const c of choices){const t=/^\*.*\*$/.test(c.text)?c.text.slice(1,-1):c.text;c.shown=c.explain.ok&&shown[k]===t;if(c.shown)c.pick=k++;}}
    const diff={set:Object.keys(S.flags).filter(f=>!P.start.flags[f]),cleared:Object.keys(P.start.flags).filter(f=>!S.flags[f])};
    return{running:!!dlg.length,note:note||null,entry:P.entry,visited:P.visited,line:d?{who:d.who,s:d.s,node:d.node,tree:d.tree,portrait:d.pc||null,expr:d.pe||null,choices:d.ch?d.ch.map(c=>c[0]):null}:null,
      choices,flags:diff,inventory:S.inv.map(i=>i.id),marks:S.marks,hero:HERO,party:[...S.party],applied:(S.preview&&S.preview.applied)||[],suppressed:(S.preview&&S.preview.suppressed)||[],
      quests:typeof QuestFX!=='undefined'?QuestFX.summary(questHost()):null};},
  dlgStop(){const P=this.dlgP;if(P){if(P.prevTree)TREES[P.key]=P.prevTree;else delete TREES[P.key];}this.dlgP=null;S.preview=null;dlg=[];this.load(this.source,this.roomId,false);draw();this.overlay();return{running:false};},
};
// Boot copy of every level's rooms as the game built them (parity tests compare the editor's rebuild against it).
window.__bootRooms={};for(const k in LEVELS)window.__bootRooms[k]=LEVELS[k].rooms;
const RE_CURSOR={nw:'nwse-resize',se:'nwse-resize',ne:'nesw-resize',sw:'nesw-resize',n:'ns-resize',s:'ns-resize',e:'ew-resize',w:'ew-resize'};
let reDown=false;
for(const type of ['pointerdown','pointermove','pointerup','pointercancel'])cv.addEventListener(type,event=>{
  const E=window.roomEditor;if(E.playing){cv.style.cursor='';return;}
  event.preventDefault();event.stopImmediatePropagation();
  const rect=cv.getBoundingClientRect(),x=(event.clientX-rect.left)*LW()/rect.width,y=(event.clientY-rect.top)*LH()/rect.height;
  if(type==='pointerdown'){cv.setPointerCapture(event.pointerId);reDown=true;}
  if(type==='pointerup'||type==='pointercancel')reDown=false;
  if(E.stage&&(E.stage.drag||(type==='pointerdown'&&E.stageHit(x,y)))){if(type==='pointerdown')E.stage.drag=E.stageHit(x,y);
    parent.postMessage({roomEditor:true,type:'stage',phase:type,marker:E.stage.drag,world:E.point(x,y),shift:event.shiftKey},location.origin);
    if(type==='pointerup'||type==='pointercancel')E.stage.drag=null;return;}
  let hits=null;
  if(type==='pointerdown')hits=E.hits(x,y);
  else if(type==='pointermove'&&!reDown){const h=E.hits(x,y);const top=h[0];E.hover=top&&top.part!=='ref'?top.path:null;cv.style.cursor=top?(top.part==='resize'?RE_CURSOR[top.handle]:'move'):'crosshair';}
  parent.postMessage({roomEditor:true,type,x,y,world:E.point(x,y),hits,alt:event.altKey,shift:event.shiftKey,ctrl:event.ctrlKey||event.metaKey},location.origin);
},true);
cv.addEventListener('wheel',event=>{const E=window.roomEditor;if(E.playing||!(event.altKey||event.ctrlKey))return;event.preventDefault();
  parent.postMessage({roomEditor:true,type:'wheel',deltaY:event.deltaY,alt:event.altKey,ctrl:event.ctrlKey},location.origin);},{passive:false,capture:true});
// Asset browser drag and drop: the editor page and this preview share an origin, so the drag data is readable here.
cv.addEventListener('dragover',event=>{if(window.roomEditor.playing)return;event.preventDefault();event.dataTransfer.dropEffect='copy';},true);
cv.addEventListener('drop',event=>{const E=window.roomEditor;if(E.playing)return;event.preventDefault();
  const rect=cv.getBoundingClientRect(),x=(event.clientX-rect.left)*LW()/rect.width,y=(event.clientY-rect.top)*LH()/rect.height;
  parent.postMessage({roomEditor:true,type:'drop',x,y,world:E.point(x,y),data:event.dataTransfer.getData('application/x-shadows-asset')||event.dataTransfer.getData('text/plain')},location.origin);},true);
// Keep editor shortcuts working while the canvas owns keyboard focus.
document.addEventListener('keydown',event=>{
  if(window.roomEditor.playing||event.key==='Tab')return;
  event.preventDefault();event.stopImmediatePropagation();
  parent.postMessage({roomEditor:true,type:'keyboard',key:event.key,shiftKey:event.shiftKey,ctrlKey:event.ctrlKey,metaKey:event.metaKey,altKey:event.altKey},location.origin);
},true);
