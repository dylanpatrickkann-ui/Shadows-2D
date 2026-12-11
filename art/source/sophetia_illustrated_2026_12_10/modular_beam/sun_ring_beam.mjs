/** Variable-range Canvas 2D renderer. Coordinates and range are engine-owned. */
export async function loadSunRingBeam(base = new URL('./', import.meta.url)) {
  const root = new URL(base, import.meta.url);
  const response = await fetch(new URL('beam_sprites.json', root));
  if (!response.ok) throw new Error(`Beam manifest: ${response.status}`);
  const manifest = await response.json();
  const pairs = await Promise.all(Object.entries(manifest).map(async ([key, frame]) => {
    const img = new Image();
    img.src = new URL(frame.file, root).href;
    await img.decode();
    return [key, {...frame, image: img}];
  }));
  return Object.fromEntries(pairs);
}

/** Calculate the visual endpoint. The caller must supply the collision-clamped target.
 * progress is normalized extension (0..1), not a game damage or timing value. */
export function beamEndpoint(origin, target, progress = 1) {
  const p = Math.max(0, Math.min(1, progress));
  return {x: origin.x + (target.x-origin.x)*p, y: origin.y + (target.y-origin.y)*p};
}

/** ctx: CanvasRenderingContext2D; sprites: output of loader or engine adapter.
 * origin/target: already projected into same coordinate space as ctx.
 * state: 'charge', 'fire', 'sustain', or 'release'.
 * scale: logical units per source-art pixel. Width stays constant with range.
 * time: elapsed seconds, used only for the scrolling texture.
 * hit: true only when the current endpoint is a real contact.
 * opacity: externally supplied fade. reducedMotion suppresses scrolling.
 */
export function drawSunRingBeam(ctx, sprites, {
  origin, target, progress=1, state='sustain', time=0, scale=0.22,
  opacity=1, hit=false, reducedMotion=false, scrollSpeed=140,
} = {}) {
  if (![origin?.x, origin?.y, target?.x, target?.y, progress, time, scale, opacity, scrollSpeed].every(Number.isFinite) || scale<=0 || opacity<=0) return;
  const end = beamEndpoint(origin, target, progress);
  const dx=target.x-origin.x, dy=target.y-origin.y;
  const length=Math.hypot(end.x-origin.x,end.y-origin.y);
  const angle=Math.atan2(dy,dx);
  const emitter = sprites[state==='charge' ? 'emitter_charge' : 'emitter_idle'];
  const body=sprites.body;
  const cap = sprites[state==='release' ? 'dissipate' : hit && progress>=1 ? (state==='fire'?'impact':'impact_sustain') : 'tip'];
  const draw = (f,x,y,sx=scale,sy=scale)=>ctx.drawImage(f.image,x-f.anchorX*sx,y-f.anchorY*sy,f.width*sx,f.height*sy);
  ctx.save();
  try {
    ctx.translate(origin.x,origin.y);
    ctx.rotate(angle);
    ctx.globalAlpha *= Math.min(1,opacity);
    if(state!=='charge' && length>0) {
      // Preserve vertical scale and artwork aspect except for the end cap at very short ranges.
      const capScaleX=Math.min(scale,length/Math.max(1,cap.anchorX));
      const capStart=length-cap.anchorX*capScaleX;
      // Blend the start of the cap over the last few source pixels of the tiled body.
      const bodyEnd=Math.min(length,capStart+24*capScaleX);
      const period=body.width*scale;
      const phase=reducedMotion?0:((time*scrollSpeed%period)+period)%period;
      if(bodyEnd>0) {
        ctx.save();
        try {
          ctx.beginPath();
          ctx.rect(0,-body.anchorY*scale,bodyEnd,body.height*scale);
          ctx.clip();
          // Mirror-joined art is a periodic texture. Cropping the final repeat is intentional.
          for(let x=phase-period;x<bodyEnd;x+=period) draw(body,x,0);
        } finally {ctx.restore();}
      }
      draw(cap,length,0,capScaleX,scale);
    }
    // Last pass hides the join at the hand and preserves the circular sun sigil.
    draw(emitter,0,0);
  } finally {ctx.restore();}
  return {endpoint:end,length,angle};
}
