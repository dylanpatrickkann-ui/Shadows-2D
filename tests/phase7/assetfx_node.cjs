// Phase 7C: the asset manager core (engine/shared/assetfx.js) under node with fake images.
// Run: node tests/phase7/assetfx_node.cjs
const A = require('../../engine/shared/assetfx.js');
let n = 0, bad = 0;
const ok = (name, c, got) => { n++; if (!c) { bad++; console.log('FAIL ' + name + (got !== undefined ? '  got: ' + JSON.stringify(got) : '')); } };
let clock = 0;
const loads = [];
// a fake <img>: setting src schedules onload (or onerror for paths containing "missing") on the next tick
function makeImage() {
  const im = { naturalWidth: 0, naturalHeight: 0, decode: () => Promise.resolve(), removeAttribute() { this._src = null; } };
  Object.defineProperty(im, 'src', { set(v) { this._src = v; loads.push(v); setTimeout(() => { if (/missing/.test(v)) im.onerror && im.onerror(); else { im.naturalWidth = 100; im.naturalHeight = 50; im.onload && im.onload(); } }, 0); }, get() { return this._src; } });
  return im;
}
const logs = [];
const owners = { 'art/alex_tank.png': 'alex' };
let party = ['evan'];
const AM = A.create({ base: 'http://x/', info: { 'art/a.png': [1000, 100, 50] }, makeImage, now: () => ++clock, log: m => logs.push(m), cachedOwner: k => owners[k] || null, party: () => party });
const tick = () => new Promise(r => setTimeout(r, 2));
(async () => {
  ok('entry from info: bytes and dimensions', AM.entry('@asset:art/a.png').bytes === 1000 && AM.entry('art/a.png').w === 100);
  ok('url uses the base hook', AM.url('@asset:art/a.png') === 'http://x/art/a.png');
  // concurrency: 8 level images, maxActive 6
  AM.maxActive = 6;
  const es = []; for (let i = 0; i < 8; i++) { const im = AM.img('@asset:art/l' + i + '.png', 'level'); es.push(AM.entry('art/l' + i + '.png')); }
  ok('level images are not requested on registration', es.every(e => e.state === 'idle'));
  es.forEach(e => AM.request(e));
  ok('at most maxActive load at once', es.filter(e => e.state === 'loading').length === 6 && es.filter(e => e.state === 'queued').length === 2);
  await Promise.all(es.map(e => AM.done(e)));
  ok('all ready after their loads; decoded counted (w*h*4)', es.every(e => e.state === 'ready') && AM.decoded() === 8 * 100 * 50 * 4);
  AM.request(es[0]);
  ok('requesting a ready asset is a cache hit, no second load', es[0].pf.hits === 1 && es[0].pf.loads === 1 && AM.stats.hits === 1);
  // need jumps the queue
  const q = []; for (let i = 0; i < 9; i++) { AM.img('@asset:art/q' + i + '.png', 'level'); q.push(AM.entry('art/q' + i + '.png')); }
  q.forEach(e => AM.request(e)); AM.need.add('art/q8.png'); AM.pump();
  await AM.done(q[8]);
  ok('a needed asset is served before older queued prefetches', q[8].state === 'ready');
  await Promise.all(q.map(e => AM.done(e)));
  // holds
  AM.hold('cine:x', ['art/l1.png']);
  ok('a held asset is never released', AM.release(es[1]) === false && es[1].state === 'ready' && AM.stats.protected === 1);
  AM.unhold('cine:x');
  ok('after unhold it releases', AM.release(es[1]) === true && es[1].state === 'idle' && es[1].pf.releases === 1);
  // budget eviction: LRU of level assets outside need/want
  AM.budget = 100 * 50 * 4 * 5; AM.need = new Set(['art/l7.png']); AM.want = new Set();
  AM.evict();
  ok('budget eviction keeps decoded under budget and keeps needed assets', AM.decoded() <= AM.budget && AM.E.get('art/l7.png').state === 'ready', AM.decoded());
  // bounded cache: a cached sheet of a character outside the party is evicted; a party member's is not
  const ce = AM.entry('art/alex_tank.png', 'cached'); ce.kind = 'slice'; let cleared = 0; ce.clears.push(() => cleared++); ce.slicers.push(() => {});
  await AM.request(ce); AM.budget = 1; party = ['alex']; AM.evict();
  ok('cached sheet of a party member stays', ce.state === 'ready');
  party = ['evan']; AM.evict();
  ok('cached sheet of a character outside the party goes (frames cleared)', ce.state === 'idle' && cleared === 1);
  // errors
  AM.img('@asset:art/missing.png', 'level'); const me = AM.entry('art/missing.png'); await AM.request(me);
  ok('a failed load is reported once with its path and marked error', me.state === 'error' && AM.missing.has('art/missing.png') && logs.some(l => l.includes('art/missing.png')));
  ok('blocking / progress / ready helpers', typeof AM.blocking() === 'boolean' && AM.progress() >= 0 && AM.ready([]) === true);
  // profiler
  AM.profile(true); AM.request(es[2]); await AM.done(es[2]);
  const rows = AM.profileRows();
  ok('profile rows carry the tracked fields', rows.length > 10 && ['id', 'scope', 'category', 'load_ms', 'decode_ms', 'hits', 'misses', 'owners', 'resident_ms', 'held_by'].every(k => k in rows[0]));
  ok('event log bounded and recording', AM.P.log.length > 0 && AM.P.log.length <= AM.P.max);
  ok('summary uses the base hook', AM.summary().base === 'http://x/');
  ok('policy defaults (trim off unless the hook says so)', AM.policy.trim_frames === false && AM.policy.prefetch_depth === 2 && A.create({ trim: true, makeImage }).policy.trim_frames === true);
  console.log(`${n - bad}/${n} asset manager core checks pass`);
  process.exit(bad ? 1 : 0);
})();
