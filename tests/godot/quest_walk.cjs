// Every quest of the game walked through the page's own quest module: node tests/godot/quest_walk.cjs <bundle content.json> <out.json>
// Three walks a quest: objectives in order; in reverse order; and with every trigger a quest of the same level listens to.
// engine/godot/tests/rules.gd repeats the same steps with the Godot module and compares flags, items, marks and effects after each.
const fs = require('fs'), Q = require('../../engine/shared/questfx.js');
const quests = JSON.parse(fs.readFileSync(process.argv[2])).QUESTS;
const flat = c => !c ? [] : Object.entries(c).flatMap(([k, v]) => k === 'all' ? v.flatMap(flat) : k === 'any' ? flat(v[0]) : [[k, v]]);
// what makes a condition true, as steps
const make = c => flat(c).flatMap(([k, v]) => k === 'flag' ? [['set', v]] : k === 'has_item' ? [['give', v]] : k === 'objective' ? [['effect', { quest: v.quest, objective: v.id, force: true }]]
  : k === 'quest' ? [['effect', { start: v.id }], ['effect', { complete: v.id, force: true }]] : []);
function host(party) {
  const H = { quests, flags: {}, party, level: 'test', inv: [], marks: 0, ran: [] };
  H.cond = c => { if (!c) return true; const [k, v] = Object.entries(c)[0];
    switch (k) { case 'flag': return !!H.flags[v]; case 'not_flag': return !H.flags[v]; case 'has_item': return H.inv.includes(v); case 'not_item': return !H.inv.includes(v); case 'in_party': return H.party.includes(v);
      case 'marks_gte': return H.marks >= v; case 'all': return v.every(H.cond); case 'any': return v.some(H.cond); case 'not': return !H.cond(v); case 'quest': case 'objective': return Q.cond(k, v, H);
      case 'follower': return v.id === 'rose'; } return true; };
  H.set = f => { H.flags[f] = 1; }; H.hasItem = i => H.inv.includes(i); H.takeItem = i => { H.inv = H.inv.filter(x => x !== i); };
  H.runEffects = l => { for (const e of l) { H.ran.push(e); const [k, v] = Object.entries(e)[0];
    if (k === 'set_flag') { H.flags[v] = 1; Q.hook('flag', { flag: v }, H); } else if (k === 'clear_flag') delete H.flags[v]; else if (k === 'add_marks') H.marks += v; else if (k === 'give_item') H.inv.push(v);
    else if (k === 'take_item') { const i = H.inv.indexOf(v); if (i >= 0) H.inv.splice(i, 1); } else if (k === 'quest') Q.effect(v, H); } };
  return H;
}
const run = (H, op) => { const [k, a, b] = op; if (k === 'tick') Q.tick(H); else if (k === 'effect') Q.effect(a, H); else if (k === 'hook') Q.hook(a, b, H); else if (k === 'set') { H.set(a); Q.hook('flag', { flag: a }, H); } else if (k === 'give') H.inv.push(a); };
const out = [];
for (const id in quests) for (const way of ['order', 'reverse', 'noise']) {
  const q = quests[id], party = [q.lead || 'evan'], H = host(party), ops = [], log = [];
  const go = op => { ops.push(op); const n = H.ran.length; run(H, op); log.push([Object.keys(H.flags).sort().join(), H.inv.join(), H.marks, H.ran.slice(n).map(e => Object.keys(e)[0]).join(), Q.state(id, H)]); };
  for (const op of [...make(q.available_if), ...make(q.start && q.start.when)]) go(op);
  go(['tick']); go(['effect', { start: id }]);
  let L = Q.allObjectives(q); if (way === 'reverse') L = [...L].reverse();
  if (way === 'noise') for (const j in quests) if ((quests[j].scope || {}).level === (q.scope || {}).level) for (const o of Q.allObjectives(quests[j])) { const t = Q.triggerOf(o); if (t) go(['hook', ...t]); }
  for (const o of L) { const t = Q.triggerOf(o); if (t) go(['hook', ...t]); for (const op of make(Q.condOf(o))) go(op); go(['effect', { quest: id, objective: o.id }]); go(['tick']); }
  go(['effect', { complete: id }]); go(['tick']); go(['effect', { complete: id }]); go(['effect', { archive: id }]);
  out.push({ id, way, party, ops, log });
}
fs.writeFileSync(process.argv[3], JSON.stringify(out));
console.log(`${out.length} walks, ${out.reduce((n, w) => n + w.ops.length, 0)} steps, ${out.filter(w => /completed|archived/.test(w.log.at(-1)[4])).length} end completed`);
