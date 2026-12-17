/* Shared pure editing operations; also exercised by Node tests. */
(function(root){
'use strict';
const copy=x=>JSON.parse(JSON.stringify(x));
function validate(level){
 if(!level||level.format!=='shadows2d.level/1'||!Array.isArray(level.rooms)||!level.rooms.length)throw Error('Expected a shadows2d.level/1 file with rooms.');
 const ids=new Set();
 for(const r of level.rooms){if(!r.id||ids.has(r.id))throw Error('Room IDs must be present and unique.');ids.add(r.id);if(!(r.size?.w>0&&r.size?.h>0))throw Error('Room dimensions must be positive.');}
 return level;
}
function uniqueId(room,prefix){const ids=new Set([...(room.props||[]),...(room.npcs||[]),...(room.triggers||[])].map(x=>x.id));let n=1;while(ids.has(prefix+'_'+n))n++;return prefix+'_'+n;}
function move(object,dx,dy){
 if(object.on_top){object.on_top.x=(object.on_top.x||0)+dx;object.on_top.inset=(object.on_top.inset||0)+dy;}
 else if(object.pos){object.pos.x+=dx;object.pos.y+=dy;}
 else if(object.area){object.area.x+=dx;object.area.y+=dy;}
 else if(typeof object.x==='number'&&typeof object.y==='number'){object.x+=dx;object.y+=dy;}
 if(object.footprint){object.footprint.x+=dx;object.footprint.y+=dy;}
}
function rect(a,b){return{x:Math.min(a.x,b.x),y:Math.min(a.y,b.y),w:Math.abs(a.x-b.x),h:Math.abs(a.y-b.y)};}
class History{
 constructor(level){this.reset(level);}
 reset(level){this.level=copy(validate(level));this.past=[];this.future=[];}
 commit(fn){const before=copy(this.level);try{fn(this.level);validate(this.level);}catch(e){this.level=before;throw e;}if(JSON.stringify(before)!==JSON.stringify(this.level)){this.past.push(before);if(this.past.length>60)this.past.shift();this.future=[];}}
 undo(){if(this.past.length){this.future.push(copy(this.level));this.level=this.past.pop();}}
 redo(){if(this.future.length){this.past.push(copy(this.level));this.level=this.future.pop();}}
}
const api={copy,validate,uniqueId,move,rect,History};if(typeof module!=='undefined')module.exports=api;else root.InteriorModel=api;
})(globalThis);
