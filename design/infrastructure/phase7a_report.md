# Phase 7A — Act II runtime prerequisites

Branch `phase7a-runtime`, from `main` 1d588e7 (2026-12-10). Scope: the six Phase 6D backlog items needed before the
Act II hubs (§11 of `phase6d_report.md`): per-character ability gates, quest journal, followers, escort / protect,
two wallets, persistent encounters, plus a noncanonical hub fixture that exercises them together.

## 0. Audit: what existed, what was extended

| Proposed feature | Found | Decision |
|---|---|---|
| Character-specific telepathy | Engine gated every warlock utility on Awakening (`useUtility` → `artOpen`) | Extended: `utility_grants` data + `utilityUnlocked()`; no new store (flags) |
| Quest journal | `QuestFX.summary()` (unfiltered rows) and a Studio journal preview; no player UI | Extended QuestFX with `journal()`; new menu tab via the existing `menuTab` registry |
| Followers | Nothing (NPCs wander or are moved by cinematics only); escort/protect listed as UNSUPPORTED | New pure module `followfx.js`; NPC drawing / talk / cinematic code reused unchanged |
| Escort / protect | Refused by the validator; escort template marked unavailable | New QuestFX objective types on the existing hook mechanism; template enabled |
| Currency | One `S.marks`; a D2 continuity rule already reports "marks" text | New `walletfx.js`; `S.marks` kept as an accessor for the local currency |
| Encounter persistence | Encounters re-armed whenever triggered; content guarded with flags | New `encounterfx.js`; state in `enc:*` flags (no competing database) |

## 1. Character-specific ability progression

- `content/characters/{evan,alex}.char.json`: `utility_grants` — Telekinesis `awakening_*`; Telepathy
  `power_telepathy_send_alex` (Fang's Point split, Ch5) and `power_telepathy_evan` (Tulio's ship, Ch6), exactly the
  approved schedule (GDD §6, G1). Both flags declared in `content/flags.json` (no content sets them yet).
- Engine: `utilityUnlocked(id, uid)` is the one rule for dispatch (`useUtility`), the U context key (falls through to
  Telekinesis instead of failing on a locked telepathy target), the Telekinesis prompt and the Powers tab ("not yet").
  It reads `S.flags` only, so switches, saves, checkpoints and hand-overs restore exactly what was earned.
- Studio: playtest `utilities` (`["telepathy"]` or `["evan:telepathy"]`) → `S.debug.utilities`; never saved.
- Continuity: `tools/campaignfx.py` adds utility grants to the power model, reports a telepathy target in a level whose
  party cannot have the flag yet (`ability_before_unlock`), and the progression simulator only offers telepathy to a
  party that has it (`utility_unlocked`, mirrors the engine).
- **Audit of other abilities** against GDD §6: Awakening (Shadow Strike both, Claw Alex), Precognition + Blade,
  Chronokinesis + Shadow Step, Devour, Time Stop, Sketch, Sophetia's join grants all match `story_grants`; Art trees
  gate their optional nodes through prerequisites on those grants. Not applied (presentation only, no engine gate to
  fix): Alex's Skyway Bar sensing (Ch4) and the pull compass (`power_pull_alex`, E8). Book Two utilities stay dormant
  (existing rule). No conflicting approved documents touched; the Rose lockpick conflict (A4) is unchanged.

## 2. Quest journal

`QuestFX.journal()` derives every row from flags; the engine tab and HUD tracker are views
(`design/rules/quest-journal.md`). Active (grouped by hub), Completed, Failed, Archived; main / optional; lead;
description; stage title; objectives (optional marked); carried quest items; evidence. Tracking and "read" badges are
UI preferences in `S.seen`. Never shown: unstarted quests, later stages, `hidden` objectives before they complete,
closed alternatives, quests of leads outside the party. Keyboard and pad follow the menu conventions.

## 3–4. Followers, escort and protect

`engine/shared/followfx.js` + engine glue (`folSync`, `folOnEnter`, `updFollowers`, `folEffect`):
follow at a configurable distance, waiting, rejoining, named destination markers (new room `markers`), permitted room
transitions, scripted separation and reunion, temporary cinematic control, dismissal, conditional availability,
checkpoint / save restoration, hand-over rules. Obstacles: depth sliding; pinned or no progress for 1.2 s, or >520 px
behind → rejoin behind the leader. One NPC instance per follower, never deleted. Not a party member.

QuestFX: `escort` (completes on `follower_arrive`; markers as intermediate checkpoints), `protect` (encounter clear only
while the follower is with the leader — no NPC health or combat stats invented), objective `while`, `hidden`, and
objective failure `fail_if` / `on_fail` / `retry` (quest failure still requires `can_fail`). Mirrored in
`tools/questfx.py`; validation requires a follower target and refuses undesigned failure.

## 5. Currency

`engine/shared/walletfx.js`, registry `currencies` in `mechanics.rules.json` (dollars, crowns; no rate, no conversion).
Effects `add_money` / `take_money` (atomic), conditions `money_gte` / `money_lt`, item `prices`, NPC `merchant.currency`
(its dialogue may only charge that currency), level `player.currency`. Legacy marks content means the local currency, so
every shipped level behaves as before; the HUD now says "dollars" (D2). Rosters keep their own wallets. Save
`save_version` 1 → 2 with a migration (marks → local wallet, rosters too). Checks in `tools/runtimefx.py`.

## 6. Persistent encounter completion

`engine/shared/encounterfx.js`: legacy (absent; unchanged behaviour, clear recorded), once, repeatable, resettable
(`reset_on: ["level_start"]`, reset effect), permanent; `rewards` once per save; `encounter` condition and
`{"encounter": {"reset"|"clear": "room/id"}}` effect; state in `enc:<level>:<room>:<id>:cleared|paid` flags; Studio
`encounter_state` overrides and a listing in `playtestState()`.

## 7. Runtime integration fixture and tests

`tests/integration/phase7a_scenarios.js` builds a noncanonical two-room hub (`zz_it_hub`, from the test_utilities
master): quest acceptance, journal updates, character-specific abilities, a follower (Rose stand-in), escort with an
intermediate checkpoint and protect with a retry, encounters in every persistence mode, crowns rewards, saves and
checkpoints, and a concluding cinematic. Interruption cases: reload mid-escort, follower separated during protect,
checkpoint rollback after a paid clear, repeated turn-in, character switch, route without the lead.

| Suite | Result |
|---|---|
| `tests/integration/test_phase7a.py` (node units, continuity, runtime data checks, 86 engine checks) | **94 / 94** |
| `tests/phase7/shared_modules_node.cjs` (wallets, encounters, followers, QuestFX additions) | **47 / 47** |
| `tests/questfx` (Python, node conformance 30/30) | OK |
| Engine regression `harness.py run` | 94 baseline values, 0 unexpected differences; 1 new expected change (the `enc:` flag in `level1.handover.flags`); 2 probes updated (menu tab list, roster wallet) |
| Phase 6D integration | 70 / 72 — the same 2 failures on unmodified `main` (decision register: `blindfold_trial`), not 7A |
| Quick suites `./shadows test` | 10 / 12 before docs; after docs the AI-context suite passes; remaining: the same pre-existing campaign test |
| Pre-existing (unchanged) | two Level 3 painted-plate / lighting probes (A5) |

## 8. Measurements

| | Before | After |
|---|---|---|
| Playable page `engine/prototype/index.html` | 1,468,185 B | 1,506,333 B (+38 KB: three modules + glue + journal) |
| Prototype build | 0.6 s | 0.6 s |
| New shared modules | — | walletfx 57 lines, encounterfx 92, followfx 116 |
| Follower update | — | one steer per follower per frame in the leader's room; collision via the existing `blocker()` |

## 9. Limitations and deferred work

- No content uses the new systems yet (the Act II scenes are unbuilt); no shipped encounter has a persistence mode.
- Followers steer without pathfinding by design; a maze-like route would rely on the rejoin rule.
- Merchants are still dialogue-driven (no shop screen); item `prices` are displayed, not a catalogue.
- `player.currency` needs the level's `LEVELS[k]` wiring line to pass it (levels are wired by hand in the engine).
- Dialogue strings that say "marks" are reported, not rewritten (author decision below).

## 10. Author decisions (not resolved)

- **A8 (new): player-facing "marks" in dialogue** — prologue Ted / stairwell dealer, Level 3 Ted's prices, Level 5
  student lines. D2 names Level 3; whether the prologue and Level 5 lines change verbatim is the author's call.
- **A9 (new): region hand-over funds** (first crowns for each lead) and **shared merchant access after the reunion** —
  economy rules require explicit authored decisions. A8 and A9 are listed in `design/gdd/decisions.md` "Still open".
- Unchanged: A1–A7 (hub interleaving, first-hub mandatory quests, blindfold trial, Rose lockpick A4, Level 3 plates A5,
  [P] side quests A6, discovery rewards A7).

Continuation manifest: `design/handoffs/phase7a.continuation.json`.
