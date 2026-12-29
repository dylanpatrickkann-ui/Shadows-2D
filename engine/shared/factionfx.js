/* Shadows 2D faction allegiance (design/rules/act2-systems.md "Factions"). Pure: relations are data
 * (content/rules/factions.factions.json); story changes are {from, toward, is} records the engine saves. */
const FactionFX = (() => {
  'use strict';
  const RELATIONS = ['hostile', 'neutral', 'friendly', 'afraid'];
  function relation(F, from, toward, story) {
    if (!from || !toward) return F.default_relation;
    for (let i = (story || []).length - 1; i >= 0; i--) { const r = story[i]; if (r.from === from && r.toward === toward) return r.is; }
    if (from === toward) return 'friendly';
    return (F.relations[from] || {})[toward] || F.default_relation;
  }
  // a faction is a name, or {default, rules: [{if, is}]} where the first rule that holds decides (who leads, what has happened)
  function pick(v, cond) {
    if (!v || typeof v === 'string') return v || null;
    for (const r of v.rules || []) if (cond(r.if)) return r.is;
    return v.default || null;
  }
  const heroFaction = (F, hero, cond) => pick(F.heroes[hero], cond);
  // story change: one record per pair; is: null forgets it
  function set(F, story, v) {
    if (!F.factions.includes(v.from) || !F.factions.includes(v.toward) || (v.is != null && !RELATIONS.includes(v.is))) return null;
    const out = (story || []).filter(r => !(r.from === v.from && r.toward === v.toward));
    if (v.is != null) out.push({ from: v.from, toward: v.toward, is: v.is });
    return out;
  }
  // the relation an actor of faction f has to the controlled hero (warlock kinship is a locked rule, not a relation)
  function towardHero(F, f, hero, o) {
    const K = F.warlock_kin;
    if (o.warlock && K && K.factions.includes(f) && !o.no_kin) return K.is;
    return relation(F, f, heroFaction(F, hero, o.cond), o.story);
  }
  return { RELATIONS, relation, pick, heroFaction, set, towardHero };
})();
if (typeof module !== 'undefined') module.exports = FactionFX;
