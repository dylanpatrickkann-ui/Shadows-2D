// Quest runtime conformance (node): engine/shared/questfx.js with the ENGINE's own cond() (extracted from
// engine/prototype/index.code.html) against tests/questfx/vectors.json; tools/questfx.py passes the same scenarios.
// Run: node tests/questfx/questfx_node.cjs
const fs = require('fs'), path = require('path');
const QuestFX = require('../../engine/shared/questfx.js');
const code = fs.readFileSync(path.join(__dirname, '../../engine/prototype/index.code.html'), 'utf8');
const a = code.indexOf('function cond(c){'), b = code.indexOf('\n', code.indexOf("case'sanity_lte'", a));
const V = JSON.parse(fs.readFileSync(path.join(__dirname, 'vectors.json'), 'utf8'));
const same = (x, y) => JSON.stringify(x) === JSON.stringify(y);
let fails = 0, n = 0;
for (const sc of V.scenarios) {
  const S = { flags: {}, inv: (sc.state.inv || []).map(id => ({ id })), marks: 0, party: sc.state.party || [], chars: {} };
  const HERO = S.party[0], isWarlock = () => false, CH = () => ({});
  const quests = Object.fromEntries(sc.quests.map(id => [id, V.quests[id]]));
  let cond;
  const H = { quests, get flags() { return S.flags; }, get party() { return S.party; }, level: 'test', cond: c => cond(c), hasItem: id => S.inv.some(i => i.id === id),
    takeItem: id => { S.inv = S.inv.filter(i => i.id !== id); }, set: f => { S.flags[f] = 1; }, clear: f => { delete S.flags[f]; },
    runEffects: list => { for (const ef of list || []) { const [k, v] = Object.entries(ef)[0];
      if (k === 'set_flag') S.flags[v] = 1; else if (k === 'clear_flag') delete S.flags[v]; else if (k === 'add_marks') S.marks += v;
      else if (k === 'give_item') { if (!S.inv.some(i => i.id === v)) S.inv.push({ id: v }); } else if (k === 'take_item') S.inv = S.inv.filter(i => i.id !== v);
      else if (k === 'quest') QuestFX.effect(v, H); } } };
  const questHost = () => H;
  eval(code.slice(a, b + 1).replace('function cond(c){', 'cond = function(c){'));
  let snap = null;
  for (const [i, op] of sc.ops.entries()) {
    const [k, x, y] = op;
    if (k === 'tick') QuestFX.tick(H);
    else if (k === 'effect') QuestFX.effect(x, H);
    else if (k === 'hook') QuestFX.hook(x, y, H);
    else if (k === 'set') { S.flags[x] = 1; QuestFX.hook('flag', { flag: x }, H); }
    else if (k === 'clear') delete S.flags[x];
    else if (k === 'give') { S.inv.push({ id: x }); }
    else if (k === 'take') S.inv = S.inv.filter(it => it.id !== x);
    else if (k === 'party') S.party = x;
    else if (k === 'force') QuestFX.force(x, y, H);
    else if (k === 'snapshot') snap = JSON.stringify({ flags: S.flags, inv: S.inv, marks: S.marks });
    else if (k === 'restore') { const r = JSON.parse(snap); S.flags = r.flags; S.inv = r.inv; S.marks = r.marks; }
    else if (k === 'check') {
      const got = {}, want = x;
      if (want.state) got.state = Object.fromEntries(Object.keys(want.state).map(q => [q, QuestFX.state(q, H)]));
      if (want.objectives) got.objectives = Object.fromEntries(Object.keys(want.objectives).map(q => [q, QuestFX.objectives(q, H).filter(o => o.done).map(o => o.id)]));
      if ('marks' in want) got.marks = S.marks;
      if (want.inv) got.inv = S.inv.map(i => i.id).sort();
      if (want.flags_has) got.flags_has = want.flags_has.filter(f => S.flags[f]);
      if (want.journal) got.journal = QuestFX.summary(H).map(r => r.id).sort();
      if (want.cond) got.cond = want.cond.map(([c]) => [c, !!cond(c)]);
      const exp = { ...want, ...(want.inv ? { inv: [...want.inv].sort() } : {}) };
      n++;
      if (!same(got, exp)) { fails++; console.log(`FAIL ${sc.name} op ${i}\n  want ${JSON.stringify(exp)}\n  got  ${JSON.stringify(got)}`); }
    }
  }
}
console.log(`${n - fails}/${n} engine quest checks pass`);
process.exit(fails ? 1 : 0);
