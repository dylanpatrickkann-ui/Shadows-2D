// Injected inside the engine closure by the localhost editor only. Never shipped.
window.roomEditor = {
  playing:false, selected:null, guides:true, source:null, roomId:null, error:null,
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
  point(x,y){const w=s2w(x,y);return{x:Math.round(w.x/K*100)/100,y:Math.round((FY0+(w.y-FT)/K)*100)/100};},
  screen(x,y){return w2s(jx(x),FT+jz(y));},
  objects(){
    if(!this.source)return[];
    const r=this.source.rooms.find(r=>r.id===this.roomId),list=[];
    const add=(path,value,at,rect)=>list.push({path,value,at,rect});
    for(const [k,v]of Object.entries(r.spawns||{}))add(['spawns',k],v,v);
    for(const key of ['props','npcs','background','colliders','exits','triggers'])
      (r[key]||[]).forEach((v,i)=>{const at=v.pos||v.area||(Number.isFinite(v.x)&&Number.isFinite(v.y)?v:null);add([key,i],v,at,key==='colliders'?{x:v.x,y:v.y,w:v.w,h:v.d}:v.area||null)});
    (r.lighting?.sources||[]).forEach((v,i)=>add(['lighting','sources',i],v,v.at));
    return list;
  },
  overlay(){
    if(!this.source||this.playing||!this.guides)return;
    const r=this.source.rooms.find(r=>r.id===this.roomId),c=ctx;
    c.save();c.setTransform(1,0,0,1,0,0);c.font='11px monospace';
    const box=(rect,color)=>{const a=this.screen(rect.x,rect.y),b=this.screen(rect.x+rect.w,rect.y+rect.h);c.strokeStyle=color;c.strokeRect(a.x,a.y,b.x-a.x,b.y-a.y);};
    if(r.floor)box({x:0,y:r.floor.top,w:r.size.w,h:r.floor.bottom-r.floor.top},'#65ed9e');
    for(const o of this.objects()){
      const active=JSON.stringify(o.path)===JSON.stringify(this.selected);const color=active?'#fff389':o.path[0]==='colliders'?'#ff7777':'#72d9ff';
      if(o.rect)box(o.rect,color);
      if(!o.at)continue;
      const s=this.screen(o.at.x,o.at.y);c.strokeStyle=color;c.fillStyle=color;c.beginPath();c.moveTo(s.x-6,s.y);c.lineTo(s.x+6,s.y);c.moveTo(s.x,s.y-6);c.lineTo(s.x,s.y+6);c.stroke();
      c.fillText(o.value.id||o.value.label||o.path.join('/'),s.x+8,s.y-7);
      if(o.path[0]==='lighting'){c.beginPath();c.ellipse(s.x,s.y,(o.value.radius||40)*K*V.zoom,(o.value.radius||40)*K*V.zoom,0,0,Math.PI*2);c.stroke();}
    }
    const feet=w2s(p.x,sy(p.z,p.y));c.fillStyle='#ffd174';c.fillRect(feet.x-3,feet.y-3,6,6);c.restore();
  },
  hit(x,y){
    const list=this.objects().filter(o=>o.at).map(o=>{const s=this.screen(o.at.x,o.at.y);return{...o,d:Math.hypot(s.x-x,s.y-y)}}).sort((a,b)=>a.d-b.d);
    return list[0]?.d<30?list[0].path:null;
  },
  play(value){this.playing=value;keys={};pressed={};if(!value){dlg=[];this.load(this.source,this.roomId,true);}cv.focus();},
};
for(const type of ['pointerdown','pointermove','pointerup','pointercancel'])cv.addEventListener(type,event=>{
  if(window.roomEditor.playing)return;
  event.preventDefault();event.stopImmediatePropagation();
  const rect=cv.getBoundingClientRect(),x=(event.clientX-rect.left)*cv.width/rect.width,y=(event.clientY-rect.top)*cv.height/rect.height;
  if(type==='pointerdown')cv.setPointerCapture(event.pointerId);
  parent.postMessage({roomEditor:true,type,x,y,world:window.roomEditor.point(x,y),hit:type==='pointerdown'?window.roomEditor.hit(x,y):null},location.origin);
},true);

// Keep editor shortcuts working while the canvas owns keyboard focus.
document.addEventListener('keydown',event=>{
  if(window.roomEditor.playing||event.key==='Tab')return;
  event.preventDefault();event.stopImmediatePropagation();
  parent.postMessage({roomEditor:true,type:'keyboard',key:event.key,shiftKey:event.shiftKey,ctrlKey:event.ctrlKey,metaKey:event.metaKey},location.origin);
},true);
