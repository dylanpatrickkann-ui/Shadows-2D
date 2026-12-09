// Narrative conformance: the ENGINE's own cond() (extracted from engine/prototype/index.code.html) against
// tests/narrative/vectors.json, the same vectors tools/narrcore.py passes. Run: node tests/narrative/narrative_node.cjs
const fs = require('fs'), path = require('path');
const code = fs.readFileSync(path.join(__dirname, '../../engine/prototype/index.code.html'), 'utf8');
const a = code.indexOf('function cond(c){'), b = code.indexOf('\n', code.indexOf("case'sanity_lte'", a));
const src = code.slice(a, b + 1);
const V = JSON.parse(fs.readFileSync(path.join(__dirname, 'vectors.json'), 'utf8'));
const out = [];
let QuestFX = null;
try { QuestFX = require('../../engine/shared/questfx.js'); } catch (e) { /* the quest runtime arrives in Phase 6B */ }
for (const [i, v] of V.vectors.entries()) {
  const st = V.states[v.state];
  const S = { flags: Object.fromEntries(st.flags.map(f => [f, 1])), inv: st.inventory.map(id => ({ id })), marks: st.marks, party: st.party, chars: {} };
  for (const [k, s] of Object.entries(st.sanity || {})) S.chars[k] = { sanity: s };
  for (const [q, s] of Object.entries(st.quests || {})) QuestFX && QuestFX.force(q, s, { flags: S.flags, quests: V.quests || {} });
  const HERO = st.hero, isWarlock = id => id === 'evan' || id === 'alex', CH = () => S.chars[HERO] || {};
  const questHost = () => ({ flags: S.flags, quests: V.quests || {}, cond: c => cond(c), hasItem: id => S.inv.some(x => x.id === id) });
  let cond;
  eval(src.replace('function cond(c){', 'cond = function(c){'));
  let got; try { got = cond(v.cond); } catch (e) { got = 'error: ' + e.message; }
  out.push({ i, ok: got === v.expect, got });
}
const bad = out.filter(x => !x.ok);
for (const x of bad) console.log('FAIL vector', x.i, JSON.stringify(V.vectors[x.i]), 'got', x.got);
console.log(`${out.length - bad.length}/${out.length} engine cond vectors pass`);
process.exit(bad.length ? 1 : 0);
