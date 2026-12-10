/* Shadows 2D wallets (Phase 7A; decision D2: Haven dollars and Imperial crowns are separate currencies).
 *
 * One pure module (no DOM, no engine globals), inlined by tools/build_prototype.py at "@include engine/shared/walletfx.js"
 * and required by node tests (tests/phase7/walletfx_node.cjs). tools/walletfx.py mirrors the rules for validation.
 *
 * Registry: RULES.currencies (content/rules/mechanics.rules.json): {default, list: {id: {name, singular, plural, region}}}.
 * State: S.wallet = {currency id: integer balance}. There is NO exchange rate and no conversion anywhere: a balance only
 * changes through authored effects (add_money / take_money, or the legacy marks effects below).
 *
 * Legacy content ("marks": add_marks, transfer_marks, marks_gte/lt, cost_marks, price_marks, level "marks") keeps working:
 * it reads and writes the LOCAL currency of the level being played (level `currency`, else the registry default,
 * dollars). Every existing level is in Haven, so existing content behaves exactly as before (D2: "Level 3's Marks become
 * dollars"). Saves written before Phase 7A ({marks: n}) migrate to {wallet: {dollars: n}}; nothing is converted.
 */
const WalletFX = (() => {
  'use strict';
  const VERSION = 'shadows2d.wallet/1';
  const reg = R => (R && R.currencies) || { default: 'dollars', list: { dollars: { singular: 'dollar', plural: 'dollars' } } };
  const ids = R => Object.keys(reg(R).list || {});
  const known = (R, c) => ids(R).includes(c);
  const int = n => (typeof n === 'number' && isFinite(n) ? Math.trunc(n) : 0);
  // a fresh wallet with every registered currency at 0 (keeps unknown keys from old data out)
  function empty(R) { const w = {}; for (const c of ids(R)) w[c] = 0; return w; }
  function norm(w, R) { const o = empty(R); for (const c in w || {}) if (known(R, c)) o[c] = int(w[c]); return o; }
  // the currency legacy "marks" content means where it runs: the level's own, else the registry default
  function local(level, R) { const c = level && level.currency; return c && known(R, c) ? c : reg(R).default; }
  const balance = (S, c) => int((S.wallet || {})[c]);
  function add(S, c, n, R) { if (!known(R, c)) return false; S.wallet = S.wallet || empty(R); S.wallet[c] = balance(S, c) + int(n); return true; }
  // cost maps {currency: amount}; strings resolve to {local: n} via `legacy`
  function costOf(cost, loc) { return typeof cost === 'number' ? { [loc]: cost } : cost || {}; }
  function canAfford(S, cost, R, loc) { const m = costOf(cost, loc); for (const c in m) if (!known(R, c) || balance(S, c) < int(m[c])) return false; return true; }
  // atomic: either every currency is charged or nothing changes
  function spend(S, cost, R, loc) { const m = costOf(cost, loc); if (!canAfford(S, m, R, loc)) return false; for (const c in m) S.wallet[c] = balance(S, c) - int(m[c]); return true; }
  function format(c, n, R) { const d = (reg(R).list || {})[c] || {}; const v = int(n); return v + ' ' + (Math.abs(v) === 1 ? d.singular || c : d.plural || c); }
  // display lines for every non-zero balance (the local one always first, even at zero)
  function lines(S, R, loc) { const out = []; const order = [loc, ...ids(R).filter(c => c !== loc)];
    for (const c of order) if (c === loc || balance(S, c)) out.push({ currency: c, amount: balance(S, c), text: format(c, balance(S, c), R) }); return out; }
  // effects: {add_money: {currency: n}} (negative allowed only when affordable), {take_money: {currency: n}} (atomic)
  function effect(k, v, S, R, loc) {
    if (k === 'add_money') { const m = costOf(v, loc); for (const c in m) if (!known(R, c)) return false;
      const neg = {}; for (const c in m) if (int(m[c]) < 0) neg[c] = -int(m[c]);
      if (Object.keys(neg).length && !canAfford(S, neg, R, loc)) return false;
      for (const c in m) add(S, c, m[c], R); return true; }
    if (k === 'take_money') return spend(S, v, R, loc);
    return false;
  }
  function cond(k, v, S, R, loc) {
    const m = costOf(v, loc);
    if (k === 'money_gte') { for (const c in m) if (balance(S, c) < int(m[c])) return false; return true; }
    if (k === 'money_lt') { for (const c in m) if (balance(S, c) >= int(m[c])) return false; return true; }
    return true;
  }
  // save migration (pre-7A {marks}) and roster hand-over records ({inv, marks|wallet, earned})
  function fromLegacy(rec, R, loc) { if (!rec) return rec; if (!rec.wallet) { rec.wallet = empty(R); rec.wallet[loc || reg(R).default] = int(rec.marks); } else rec.wallet = norm(rec.wallet, R); delete rec.marks; return rec; }
  return { VERSION, ids, known, empty, norm, local, balance, add, canAfford, spend, format, lines, effect, cond, fromLegacy };
})();
if (typeof module !== 'undefined') module.exports = WalletFX;
