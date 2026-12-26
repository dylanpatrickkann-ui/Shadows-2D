"""Checks for enemy AI data (design/rules/enemy-ai.md): modules in content/ai/, "ai" blocks in content/enemies/,
and AI keys in level encounters (spawn "ai" patches, wave "when", encounter "reactions", "anchors").

The vocabularies below mirror the engine tables AI_MOVES / AI_CONDS / AI_ACTS and the event names in
engine/prototype/index.code.html. When you add a key there, add it here too: engine_vocab_mismatches() compares them
(run by tests/validator/test_v4_rules.py).
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

A2_ENGINE = ROOT / "engine/shared/act2_systems.js"   # Act II components: AI_MOVES_A2 / AI_CONDS_A2 / AI_ACTS_A2 (merged into the engine tables)
MOVES = {"orbit", "shield_line", "to_ward", "hold", "wander", "approach", "keep_distance", "retreat", "strafe", "to_anchor", "dash", "leap", "flee", "follow"}
AI_CONDS = {"player_within", "player_beyond", "player_x_within", "player_depth_within", "hp_below", "hp_above",
            "player_hp_below", "player_attacking", "player_dashing", "player_casting", "player_airborne",
            "player_elevated", "player_behind_cover", "near_cover", "player_facing", "player_in_area", "phase", "state",
            "attacking", "attack_phase", "var_gte", "var_lte", "allies_gte", "allies_lte", "time_in_state_gte",
            "fight_time_gte", "hits_taken_gte", "hurt_within", "cooldown_ready", "chance", "aggro", "all", "any", "not",
            # allegiance, guard and vanish (bestiary S04/S06/S11/S12, 2026-12-21)
            "hero", "hero_warlock", "provoked", "provoked_by", "disposition", "player_speed_gte", "hidden", "guarding",
            # Act II components (design/rules/enemy-ai.md)
            "in_ward", "player_in_ward", "has_ward", "airborne", "target_is", "ally_hp_below", "has_status", "player_status", "has_barrier",
            "relation_to_hero", "foreseen"}
LEVEL_CONDS = {"follower", "encounter", "route", "status", "suppressed", "in_mist", "relation", "clues_gte", "quest", "objective", "flag", "not_flag", "has_item", "not_item", "marks_gte", "marks_lt", "sanity_lte", "in_party",
               "inventory_empty", "all", "any", "not"}
ENC_CONDS = {"alive_lte", "elapsed_gte", "wave_cleared", "boss_hp_below"} | LEVEL_CONDS
AI_ACTS = {"goto", "attack", "set", "add", "say", "bark", "heal", "invulnerable", "cooldown", "face_player", "aggro",
           "sparks", "teleport", "push_player", "hit", "projectile", "zone", "spawn", "die", "leave", "buff", "shake", "hitstop", "vfx",
           "disposition", "guard", "hide", "emerge",
           "status", "self_status", "expose", "ward", "barrier", "shield_ally", "heal_ally", "rally", "order", "fly", "illusions", "end_illusions"}
DISPOSITIONS = {"hostile", "neutral", "afraid", "friendly"}
LEVEL_EFFECTS = {"follower", "encounter", "allegiance", "mist_command", "ally_action", "clue", "memory", "devour", "drill", "blindfold", "route",
                 "catch_up", "event", "quest", "cinematic", "set_flag", "clear_flag", "give_item", "take_item", "add_marks", "transfer_marks", "xp", "sanity", "bark",
                 "anim", "unlock_exit", "start_dialogue", "start_encounter", "end_level", "checkpoint", "todo", "script",
                 "npc_anim", "enemy_anim", "objective", "board", "perception", "perception_clear", "intrusion"}
EVENTS = {"spawn", "aggro", "hurt", "ally_hurt", "staggered", "attack_start", "hit_player", "player_evaded", "blocked",
          "shot_blocked", "phase", "death", "ally_died", "tick", "player_attack", "player_dash", "player_cast",
          "player_jump", "yield", "ally_yielded",
          "disposition", "guarded", "guard_break", "hidden", "emerged", "fled",
          "hurt_light", "barrier_broken", "illusion_broken", "interrupted", "rallied", "order", "took_off", "landed", "shot_deflected",
          "warlock_command", "command_refused"}
ENC_EVENTS = {"start", "wave", "tick", "enemy_died", "clear"}
PHASES = ("tell", "active", "recover")
ANCHORS = {"player", "self", "home", "behind_player", "front_of_player", "cover"}
STATE_KEYS = {"move", "duration", "then", "exit_if", "on_enter", "on_exit", "anim", "y"}
ATTACK_KEYS = {"range", "weight", "cooldown", "if", "tell", "active", "recover", "then", "chain", "depth_max", "magical", "dispellable", "interruptible", "sprite"}
PHASE_KEYS = {"duration", "move", "hit", "events", "on_start", "on_end", "super_armor", "stagger_immune", "anim", "y",
              "face", "then"}


def merge(a, b):
    if b is None:
        return None
    if not isinstance(b, dict) or not isinstance(a, dict):
        return copy.deepcopy(b)
    o = dict(a)
    for k, v in b.items():
        m = merge(a.get(k), v)
        if m is None:
            o.pop(k, None)
        else:
            o[k] = m
    return o


def compile_def(src, modules, errs, where, base=None):
    """Same layering as the engine's aiDef: modules in "use" order, then the block itself, then add_reactions."""
    base = base or {}
    for m in src.get("use", []):
        if m not in modules:
            errs.append(f"{where}: unknown AI module '{m}' (content/ai/{m}.ai.json)")
            continue
        base = compile_def(modules[m], modules, errs, f"content/ai/{m}.ai.json", base)
    o = merge(base, {k: v for k, v in src.items() if k not in ("use", "add_reactions")})
    if src.get("add_reactions"):
        o["reactions"] = list(o.get("reactions", [])) + list(src["add_reactions"])
    return o


def check_def(d, enemies, errs, where, anchors=None):
    states = set(d.get("states", {})) | {"staggered"}
    attacks = set(d.get("attacks", {}))

    def target(t, w):
        if t is None:
            return
        if t == "@attack":
            return
        if isinstance(t, str) and t.startswith("attack:"):
            if t[7:] not in attacks:
                errs.append(f"{w}: unknown attack '{t[7:]}'")
        elif t not in states:
            errs.append(f"{w}: unknown state '{t}'")

    def anchor(a, w):
        if not isinstance(a, str) or a in ANCHORS:
            return
        if a.startswith("anchor:"):
            if anchors is not None and a[7:] not in anchors:
                errs.append(f"{w}: anchor '{a[7:]}' is not in this encounter's anchors or the room's spawns")
            return
        errs.append(f"{w}: unknown anchor '{a}'")

    def conds(c, w, vocab=AI_CONDS | LEVEL_CONDS):
        if c is None:
            return
        if isinstance(c, list):
            for x in c:
                conds(x, w, vocab)
            return
        if not isinstance(c, dict):
            errs.append(f"{w}: condition must be an object")
            return
        for k, v in c.items():
            if k not in vocab:
                errs.append(f"{w}: unknown condition '{k}'")
            elif k in ("all", "any"):
                conds(v, w, vocab)
            elif k == "not":
                conds(v, w, vocab)
            elif k == "cooldown_ready" and v not in attacks:
                errs.append(f"{w}: cooldown_ready -> unknown attack '{v}'")
            elif k == "state" and v not in states:
                errs.append(f"{w}: state -> unknown state '{v}'")
            elif k == "phase" and v not in {p.get("id") for p in d.get("phases", [])}:
                errs.append(f"{w}: phase -> unknown phase '{v}'")

    def actions(lst, w):
        for a in lst or []:
            if not isinstance(a, dict):
                errs.append(f"{w}: action must be an object")
                continue
            conds(a.get("if"), w)
            for k, v in a.items():
                if k == "if":
                    continue
                if k not in AI_ACTS and k not in LEVEL_EFFECTS:
                    errs.append(f"{w}: unknown action '{k}'")
                elif k == "goto":
                    target(v, f"{w}.goto")
                elif k == "attack":
                    for x in (v if isinstance(v, list) else [v]):
                        if x not in attacks:
                            errs.append(f"{w}: attack -> unknown attack '{x}'")
                elif k == "spawn":
                    if v.get("enemy_type") not in enemies:
                        errs.append(f"{w}: spawn -> unknown enemy_type '{v.get('enemy_type')}'")
                    anchor(v.get("at"), w)
                elif k in ("zone", "teleport"):
                    anchor(v.get("at") if k == "zone" else (v.get("to") if isinstance(v, dict) else v), w)
                elif k == "cooldown":
                    for x in v:
                        if x not in attacks:
                            errs.append(f"{w}: cooldown -> unknown attack '{x}'")

    def move(m, w):
        if not m:
            return
        if m.get("type") not in MOVES:
            errs.append(f"{w}: unknown move type '{m.get('type')}' ({', '.join(sorted(MOVES))})")
        for k in ("on_blocked", "arrive"):
            if k in m:
                target(m[k], f"{w}.{k}")
        anchor(m.get("anchor"), w)
        anchor(m.get("to"), w)

    for k in ("start", "engage", "fallback", "leash_state"):
        if k in d:
            target(d[k], f"{where}: {k}")
    if "start" in d and d["start"] not in states:
        errs.append(f"{where}: start must be a state")
    st = d.get("stagger", {})
    if st.get("state") and st["state"] not in states:
        errs.append(f"{where}: stagger.state -> unknown state '{st['state']}'")
    for sid, s in d.get("states", {}).items():
        w = f"{where}: states.{sid}"
        for k in s:
            if k not in STATE_KEYS and not k.startswith("_"):
                errs.append(f"{w}: unknown key '{k}'")
        move(s.get("move"), w)
        nx = s.get("then")
        if isinstance(nx, list):
            for tr in nx:
                conds(tr.get("if"), w)
                target(tr.get("to"), f"{w}.then")
        else:
            target(nx, f"{w}.then")
        for tr in s.get("exit_if", []):
            conds(tr.get("if"), w)
            target(tr.get("to"), f"{w}.exit_if")
        actions(s.get("on_enter"), w)
        actions(s.get("on_exit"), w)
    for aid, a in d.get("attacks", {}).items():
        w = f"{where}: attacks.{aid}"
        for k in a:
            if k not in ATTACK_KEYS and not k.startswith("_"):
                errs.append(f"{w}: unknown key '{k}'")
        if not any(p in a for p in PHASES):
            errs.append(f"{w}: needs at least one of tell / active / recover")
        conds(a.get("if"), w)
        r = a.get("range")
        if r is not None and not (isinstance(r, list) and len(r) == 2 and r[0] <= r[1]):
            errs.append(f"{w}: range must be [min, max] in engine px")
        if a.get("chain"):
            if a["chain"].get("to") not in attacks:
                errs.append(f"{w}: chain -> unknown attack '{a['chain'].get('to')}'")
        for ph in PHASES:
            P = a.get(ph)
            if not P:
                continue
            for k in P:
                if k not in PHASE_KEYS and not k.startswith("_"):
                    errs.append(f"{w}.{ph}: unknown key '{k}'")
            move(P.get("move"), f"{w}.{ph}")
            actions(P.get("on_start"), f"{w}.{ph}")
            actions(P.get("on_end"), f"{w}.{ph}")
            for i, ev in enumerate(P.get("events", [])):
                actions(ev.get("do"), f"{w}.{ph}.events[{i}]")
            if (P.get("hit") or P.get("events")) and ph != "active":
                errs.append(f"{w}.{ph}: hits and timed events belong in 'active'")
            target(P.get("then"), f"{w}.{ph}.then")
        target(a.get("then"), f"{w}.then")
    ids = set()
    for i, P in enumerate(d.get("phases", [])):
        w = f"{where}: phases[{i}]"
        if not P.get("id") or P["id"] in ids:
            errs.append(f"{w}: needs a unique id")
        ids.add(P.get("id"))
        conds(P.get("when"), w)
        for x in P.get("attacks", []) + list(P.get("weights", {})):
            if x not in attacks:
                errs.append(f"{w}: unknown attack '{x}'")
        target(P.get("goto"), f"{w}.goto")
        actions(P.get("on_enter"), w)
    disp = d.get("disposition")
    if disp is not None:
        w = f"{where}: disposition"
        if not isinstance(disp, dict):
            errs.append(f"{w}: must be an object")
        else:
            if disp.get("default", "hostile") not in DISPOSITIONS:
                errs.append(f"{w}.default: one of {sorted(DISPOSITIONS)}")
            for rid, r in (disp.get("rules") or {}).items():
                if r is None:
                    continue
                if r.get("is") not in DISPOSITIONS:
                    errs.append(f"{w}.rules.{rid}.is: one of {sorted(DISPOSITIONS)}")
                conds(r.get("if"), f"{w}.rules.{rid}")
            for k, sid in (disp.get("states") or {}).items():
                if k not in DISPOSITIONS:
                    errs.append(f"{w}.states: unknown disposition '{k}'")
                target(sid, f"{w}.states.{k}")
            if disp.get("default", "hostile") != "hostile" or any((r or {}).get("is") == "afraid" for r in (disp.get("rules") or {}).values()):
                if "afraid" in {(r or {}).get("is") for r in (disp.get("rules") or {}).values()} | {disp.get("default")} \
                        and not (disp.get("states") or {}).get("afraid") and "flee" not in states:
                    errs.append(f"{w}: can become afraid but has no states.afraid and no 'flee' state")
    g = d.get("guard")
    if g is not None:
        for sid in g.get("states", []):
            if sid not in states:
                errs.append(f"{where}: guard.states -> unknown state '{sid}'")
        if g.get("break_state"):
            target(g["break_state"], f"{where}: guard.break_state")
        if g.get("arc", "front") not in ("front", "all"):
            errs.append(f"{where}: guard.arc must be front or all")
    for i, r in enumerate(d.get("reactions", [])):
        w = f"{where}: reactions[{i}]"
        if r.get("on") not in EVENTS:
            errs.append(f"{w}: unknown event '{r.get('on')}' ({', '.join(sorted(EVENTS))})")
        if r.get("on") == "tick" and not r.get("once") and not r.get("cooldown") and not (r.get("if") or {}).get("flag"):
            errs.append(f"{w}: a tick reaction needs once, cooldown or a flag condition (it is checked every frame)")
        conds(r.get("if"), w)
        actions(r.get("do"), w)


def check_sprite(r, errs, where):
    """A render block with kind "sprite": its cast actor exists and every frame it names is there."""
    meta = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))
    ch = meta.get(r.get("cast"), {}).get("chars", {}).get(r.get("char"))
    if not ch:
        errs.append(f"{where}: render cast/char {r.get('cast')}/{r.get('char')} not in atlas_meta.json")
        return
    anims = ch.get("anims", {})
    for k, fr in (r.get("attack_frames") or {}).items():
        n = len(anims.get(k, []))
        for ph, idx in fr.items():
            if any(i >= n for i in idx):
                errs.append(f"{where}: render.attack_frames.{k}.{ph} past the {n} frames of anim '{k}'")
    for st, a in (r.get("state_anims") or {}).items():
        if isinstance(a, dict):   # {"anim", "frames", "once", "fps"}
            n = len(anims.get(a.get("anim"), []))
            if not n or any(i >= n for i in a.get("frames", [])):
                errs.append(f"{where}: render.state_anims.{st}: anim '{a.get('anim')}' has {n} frames")


def ai_checks(docs):
    errs = []
    modules = {d["id"]: d for _, t, d in docs if t == "ai_module"}
    enemies = {d["id"]: d for _, t, d in docs if t == "enemy"}
    for rel, t, d in docs:
        if t == "ai_module" and d.get("format") != "shadows2d.ai/1":
            errs.append(f"{rel}: format must be shadows2d.ai/1")
    for eid, e in enemies.items():
        if "ai" not in e:
            continue
        where = f"content/enemies/{eid}.enemy.json"
        d = compile_def(e["ai"], modules, errs, where)
        check_def(d, enemies, errs, where)
        if "defeat" in e:   # non-lethal defeat: the state the enemy gives up in, which must lead to the "leave" action
            df = e["defeat"] or {}
            if df.get("state") not in d.get("states", {}):
                errs.append(f"{where}: defeat.state -> unknown state '{df.get('state')}'")
            elif not any("leave" in a for s in d["states"].values() for a in s.get("on_enter", []) if isinstance(a, dict)):
                errs.append(f"{where}: defeat needs a state with the 'leave' action (the encounter could never clear)")
        r = e.get("render", {})
        if r and r.get("kind") not in ("figure", "brute", "orb", "drone", "sprite", "beast", "bird"):
            errs.append(f"{where}: render.kind must be figure, brute, orb, drone, sprite, beast or bird")
        if r.get("death") not in (None, "fade", "collapse", "disperse", "shutdown"):
            errs.append(f"{where}: render.death must be fade, collapse, disperse or shutdown")
        if r.get("kind") == "sprite":   # cast atlas character (art/atlases/prototype/atlas_meta.json) with anims
            check_sprite(r, errs, where)
        if r and r.get("kind") == "drone" and not e.get("flies"):
            errs.append(f"{where}: render kind 'drone' goes with \"flies\": true")
        if r and e.get("flies") and r.get("kind") not in ("drone", "orb", "bird", "sprite"):
            errs.append(f"{where}: a flying enemy draws as drone, orb, bird or sprite")
    for rel, t, lv in docs:
        if t != "level":
            continue
        for room in lv.get("rooms", []):
            for en in room.get("encounters", []):
                w0 = f"{rel}: {room.get('id')}/{en.get('id')}"
                anchors = set(en.get("anchors", {})) | set(room.get("spawns", {}))
                for wi, wave in enumerate(en.get("waves", [])):
                    if "when" in wave:
                        _enc_conds(wave["when"], errs, f"{w0}.waves[{wi}].when")
                    for si, s in enumerate(wave.get("spawns", [])):
                        e = enemies.get(s.get("enemy_type"))
                        if e is None:
                            continue
                        if ("ai" in s or "boss" in s or "start_state" in s) and "ai" not in e:
                            errs.append(f"{w0}.waves[{wi}].spawns[{si}]: ai/boss/start_state need an enemy with an \"ai\" block")
                            continue
                        if "render" in s:   # per-spawn look on top of the enemy file's render (never behaviour or numbers)
                            wr = f"{w0}.waves[{wi}].spawns[{si}]"
                            if "ai" not in e:
                                errs.append(f"{wr}: render needs an enemy with an \"ai\" block")
                            rr = merge(e.get("render", {}), s["render"])
                            if rr.get("kind") == "sprite":
                                check_sprite(rr, errs, wr)
                        if "ai" in e:
                            d = compile_def(e["ai"], modules, errs, w0)
                            if s.get("ai"):
                                d = compile_def(s["ai"], modules, errs, w0, d)
                            check_def(d, enemies, errs, f"{w0}.waves[{wi}].spawns[{si}]", anchors)
                            if s.get("start_state") and s["start_state"] not in set(d.get("states", {})) | {"staggered"}:
                                errs.append(f"{w0}.waves[{wi}].spawns[{si}]: unknown start_state '{s['start_state']}'")
                for i, r in enumerate(en.get("reactions", [])):
                    w = f"{w0}.reactions[{i}]"
                    if r.get("on") not in ENC_EVENTS:
                        errs.append(f"{w}: unknown encounter event '{r.get('on')}' ({', '.join(sorted(ENC_EVENTS))})")
                    _enc_conds(r.get("if"), errs, w)
                    for a in r.get("do", []):
                        for k, v in a.items():
                            if k == "spawn_wave":
                                if not (isinstance(v, int) and 0 <= v < len(en.get("waves", []))):
                                    errs.append(f"{w}: spawn_wave -> no wave {v}")
                            elif k not in LEVEL_EFFECTS:
                                errs.append(f"{w}: unknown effect '{k}'")
    return errs


def _enc_conds(c, errs, w):
    if c is None:
        return
    for x in (c if isinstance(c, list) else [c]):
        for k, v in x.items():
            if k not in ENC_CONDS:
                errs.append(f"{w}: unknown encounter condition '{k}' ({', '.join(sorted(ENC_CONDS - LEVEL_CONDS))} or a level condition)")
            elif k in ("all", "any", "not"):
                _enc_conds(v, errs, w)


def engine_vocab_mismatches(code):
    """Compare AI_MOVES / AI_CONDS / AI_ACTS keys in the engine code with the sets above."""
    import re
    out = []
    for name, mine in (("AI_MOVES", MOVES), ("AI_CONDS", AI_CONDS), ("AI_ACTS", AI_ACTS - {"bark"})):
        m = re.search(r"const " + name + r"=\{(.*?)\n(?:const |function )", code, re.S)
        if not m:
            out.append(f"{name} not found in the engine")
            continue
        body = m.group(1)
        extra = re.search(r"const " + name + r"_A2=\{(.*?)\n(?:const |Object)", A2_ENGINE.read_text(encoding="utf-8"), re.S) if A2_ENGINE.is_file() else None
        keys = set(re.findall(r"(?:^|[,{\s])(\w+):\(e,", body + ("\n" + extra.group(1) if extra else "")))
        if keys != mine:
            out.append(f"{name}: engine only {sorted(keys - mine)}, validator only {sorted(mine - keys)}")
    return out


if __name__ == "__main__":
    print(json.dumps(sorted(MOVES)))
