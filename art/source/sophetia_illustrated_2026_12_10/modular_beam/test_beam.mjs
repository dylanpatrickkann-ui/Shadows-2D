import assert from 'node:assert/strict';
import fs from 'node:fs';
import {drawSunRingBeam,beamEndpoint} from './sun_ring_beam.mjs';
const manifest=JSON.parse(fs.readFileSync(new URL('./beam_sprites.json',import.meta.url)));
const sprites=Object.fromEntries(Object.entries(manifest).map(([key,f])=>[key,{...f,image:key}]));
const ctx={globalAlpha:1,depth:0,calls:[],save(){this.depth++},restore(){this.depth--},translate(){},rotate(){},beginPath(){},rect(...a){assert(a.every(Number.isFinite))},clip(){},drawImage(...a){assert(a.slice(1).every(Number.isFinite));assert(a[3]>0&&a[4]>0);this.calls.push(a)}};
const origin={x:0,y:0};
for (const target of [{x:0,y:0},{x:1,y:0},{x:300,y:0},{x:4000,y:0},{x:-700,y:200}]) {
  for(const state of ['charge','fire','sustain','release'])for(const progress of [0,0.25,1]){
    ctx.calls=[];ctx.globalAlpha=1;
    const result=drawSunRingBeam(ctx,sprites,{origin,target,state,progress,hit:true,time:2});
    assert.equal(ctx.depth,0);assert.deepEqual(result.endpoint,beamEndpoint(origin,target,progress));
    assert(ctx.calls.length>=1);
    if(state==='sustain'&&progress===1&&target.x===4000)assert(ctx.calls.filter(x=>x[0]==='body').length>20);
  }
}
console.log('PASS: 60 state/range combinations; endpoint, positive sizes, context balance, long-range tiling. Mock context, not pixel rendering.');
