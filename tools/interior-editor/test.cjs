// Run: node tools/interior-editor/test.cjs
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const M=require('./model.js');
const path=require('node:path');
const fixture=process.argv[2]||path.join(__dirname,'../../content/levels/level4_sneaking_out/level4_sneaking_out.level.json');
const level=JSON.parse(fs.readFileSync(fixture,'utf8'));
const h=new M.History(level);
assert.deepEqual(h.level,level,'Opening a level preserves all fields');
h.commit(l=>{l.rooms[0].props[0].custom_future_key={keep:true};M.move(l.rooms[0].props[0],3,4);});
const edited=M.copy(h.level);h.undo();assert.deepEqual(h.level,level);h.redo();assert.deepEqual(h.level,edited);
const before=M.copy(h.level);assert.throws(()=>h.commit(l=>l.rooms=[]));assert.deepEqual(h.level,before,'Invalid edits roll back');
const p={pos:{x:2,y:4},footprint:{x:1,y:3,w:5,h:6}};M.move(p,5,-2);assert.deepEqual(p,{pos:{x:7,y:2},footprint:{x:6,y:1,w:5,h:6}});
const attached={pos:{x:0,y:190},on_top:{of:'desk',x:3,inset:1}};M.move(attached,2,4);assert.deepEqual(attached.on_top,{of:'desk',x:5,inset:5});assert.equal(attached.pos.y,190);
assert.deepEqual(M.rect({x:8,y:9},{x:2,y:3}),{x:2,y:3,w:6,h:6});
assert.equal(M.uniqueId({props:[{id:'inspect_1'}],triggers:[{id:'inspect_2'}]},'inspect'),'inspect_3');
// DOM smoke test: load the actual controller, open fixture, add/edit/undo/export.
const elements=new Map();const noop=()=>{};
const context=new Proxy({},{get:()=>noop,set:()=>true});
function element(){return{value:'',files:[],width:0,height:0,textContent:'',children:[],replaceChildren(...c){this.children=c;},getContext:()=>context,getBoundingClientRect:()=>({left:0,top:0}),setPointerCapture:noop,click:noop};}
const document={getElementById(id){if(!elements.has(id))elements.set(id,element());return elements.get(id);},createElement:element};
document.getElementById('zoom').value='3';document.getElementById('snap').value='1';
const sandbox={InteriorModel:M,document,Image:class{constructor(){this.complete=true;this.naturalWidth=100;}},Option:class{constructor(text,value){this.text=text;this.value=value;}},fetch:async()=>({ok:true,json:async()=>({frames:{test_sprite:{x:0,y:0,w:12,h:20}}})}),window:{addEventListener:noop},Blob,URL,setTimeout,confirm:()=>true};
vm.createContext(sandbox);vm.runInContext(fs.readFileSync(path.join(__dirname,'editor.js'),'utf8'),sandbox);
sandbox.fixture=level;vm.runInContext('load(fixture); frames={test_sprite:{x:0,y:0,w:12,h:20}}; palette();',sandbox);
assert.equal(document.getElementById('rooms').children.length,level.rooms.length);
const count=level.rooms[0].props.length;document.getElementById('palette').children[0].onclick();
assert.equal(vm.runInContext('room().props.length',sandbox),count+1);
document.getElementById('undo').onclick();assert.equal(vm.runInContext('room().props.length',sandbox),count);
document.getElementById('redo').onclick();assert.equal(vm.runInContext('room().props.length',sandbox),count+1);
document.getElementById('roomSettings').onclick();assert.ok(document.getElementById('json').value.includes('camera'));
console.log('OK: lossless load, editing, attachments, collision, rollback, undo/redo, controller smoke checks');
