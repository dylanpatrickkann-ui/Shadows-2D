# Opening reel (new game -> prologue_party): painted-plate rooms, one cinematic per shot, dialogue for the narration and the
# boys' lines. Writes content/levels/opening/ (level, dialogue/, cinematics/) entirely; re-run after editing this file.
# Usage: python tools/layout_opening.py
# Sources: design/general_design_notes.md (Opening cinematic, approved direction 2026-11-30),
# design/levels/art_2026-12-05/handoffs/Opening_Cinematic_Art_Handoff and Opening_Extension_and_Haven_Phone_UI_Handoff.
# Plates are drawn straight from art/source/ (no runtime copies); overlays come from the opening_fx / opening_backdrops kits
# (art/requests/opening_fx.board_atlas.json) and the phone UI from haven_phone_ui. Narration and phone text are runtime text.
# Each cinematic's outro ends with a "transition" step to the next shot (TRANS: fade through black, cross-dissolve or cut;
# design/rules/cinematics.md "Transitions between shots"): the outgoing shot keeps its camera, zoom, move, lighting,
# overlays and letterbox until it is concealed, and the next shot is framed before it is revealed. The last shot fades to
# black inside the cinematic and its "end" hands over to prologue_party, which starts fresh (exactly like the Prologue
# button). "skip_end" skips the whole reel to prologue_party (it replaces the transition too).
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'content/levels/opening'
K = 220 / 150                    # engine px per JSON px
PH = 941                         # plate height (generation size); plates cover the 544 px screen height
S = 544 / PH                     # engine px per plate px
YB = 330                         # floor depth every overlay prop stands at (JSON)
BASE = 300 + (YB - 190) * K      # screen y of that depth at elev 0
SRC = 'art/source/opening_cinematic_2026-12-05/'
EXT = 'art/source/opening_extension_2026-12-05/'
PROPOSED = 'PROPOSED dialogue (Opening_Extension handoff 2026-12-05): exact wording pending author review.'


def prop(id_, sprite, px, py, hp, fh, **k):
    """An overlay with its bottom centre on plate pixel (px, py), hp plate px tall (fh = the frame's logical height)."""
    return {"id": id_, "sprite": sprite, "atlas": k.pop('atlas', 'opening_fx_atlas'), "pos": {"x": round(px * S / K, 2), "y": YB},
            "elev": round((BASE - py * S) / K, 2), "scale": round(hp * S / fh, 4), "solid": False, **k}


def shot(px, py, zoom=1.0, move=None, wait=False):
    v = {"x": round(px * S / K, 2), "y": YB, "h": round((BASE - py * S) / K, 2), "zoom": zoom}
    if move:
        v.update(move=move, ease="smooth")
    if wait:
        v["wait"] = True
    return {"shot": v}


def room(id_, name, image, props=(), triggers=(), width=1672):
    w = round(width * S / K, 2)
    return {"id": id_, "name": name, "size": {"w": w, "h": 360}, "floor": {"top": 300, "bottom": 340},
            "camera": {"mode": "fixed", "zoom": 1, "bounds": {"x": 0, "y": -14.5455, "w": w, "h": 370.9091}, "outside_fill": "#000000"},
            "lighting": "Painted plate; no runtime lighting.", "spawns": {"start": {"x": round(w / 2, 2), "y": 320}},
            "background": [], "exits": [], "hide_hero": True, "style": {"d": "painted", "grid": [0, 0]},
            "painted": {"image": image, "top": -14.5455, "height": 370.9091, "smooth": True}, "props": list(props), "triggers": list(triggers), "npcs": []} | ({"lighting": LIGHTING[id_]} if id_ in LIGHTING else {})


def dialogue(id_, title, nodes, notes):
    sp = {"narrator": {"name": "", "character": "narrator"}, "evan": {"name": "Evan", "character": "evan"}, "alex": {"name": "Alex", "character": "alex"}}
    ns, keys = {}, [f"n{i}" for i in range(len(nodes))]
    for i, (who, lines) in enumerate(nodes):
        ns[keys[i]] = {"speaker": who, "lines": lines, "next": keys[i + 1] if i + 1 < len(nodes) else "@end"}
    return {"format": "shadows2d.dialogue/1", "id": id_, "title": title, "speakers": sp, "entry": [{"node": "n0"}], "nodes": ns, "notes": notes}


DLG, CINES, ROOMS = [], [], []
SKIP = [{"phone": None}, {"fade": {"to": 1, "duration": 0.4}}, {"end_level": "prologue_party"}]
# 2026-12-19: the playable Haven morning (Evan; tools/layout_haven_morning.py) sits between the history shots and Alex's alarm.
# The Project hands over to it, and it hands back to op_alarm (player.entry_from below). Skipping a history shot goes to the
# playable section; skipping a present-day shot still goes to prologue_party.
HISTORY = ("op_elysium", "op_fall", "op_hall", "op_haven", "op_project")
SKIP_HISTORY = [{"phone": None}, {"fade": {"to": 1, "duration": 0.4}}, {"end_level": "haven_morning"}]


# How each shot hands over to the next (keyed by the outgoing room). Timing of a fade through black is unchanged from the
# 2026-12-05 chain (0.7 s out, 0.1 s covered, 0.9 s in); a dissolve overlaps the two plates for its length while the
# incoming shot already plays. Reasons in design/rules/cinematics.md ("Opening reel transitions").
FADE = {"style": "fade", "fade": 0.7, "hold": 0.1, "fade_in": 0.9}
TRANS = {
    "op_elysium": {"style": "dissolve", "fade_in": 1.6},   # the same city before and during its fall
    "op_fall": {"style": "dissolve", "fade_in": 1.4},      # "The Empire declared its victory" -> the victory hall
    "op_hall": {"style": "fade", "fade": 0.9, "hold": 0.3, "fade_in": 1.1},   # "But ...": the turn from the Empire to the refuge
    "op_haven": {"style": "dissolve", "fade_in": 1.2},     # Haven waited -> what Haven did
    "op_alarm": {"style": "dissolve", "fade_in": 0.8},     # the alarm is silenced -> the phone in the same hand
    "op_phone": FADE,                                      # time passes; outside
    "op_waiting": {"style": "cut"},                        # Evan's line -> Alex's answer (reverse shot)
    "op_emerges": {"style": "dissolve", "fade_in": 1.2},   # out of the door -> on their way
    "op_walk": {"style": "fade", "fade": 0.9, "hold": 0.2, "fade_in": 1.0},   # morning -> afternoon
    "op_skatepark": {"style": "dissolve", "fade_in": 1.6}, # afternoon -> sunset
    "op_sunset": {"style": "dissolve", "fade_in": 1.6},    # sunset -> evening
}
LAST_FADE = [{"fade": {"to": 1, "duration": 1.4, "wait": True}}, {"hold": 0.1}]   # the reel's last shot (then end_level)


def cine(id_, room_id, intro, dlg=None, cues=None, outro=(), nxt=None, notes="", intro_pre=()):
    end, outro = [{"phone": None}], list(outro)
    if room_id == "op_project":
        end.append({"end_level": "haven_morning"})   # already on black
    elif nxt:
        outro.append({"transition": {"room": nxt[0], "spawn": "start", "cinematic": nxt[1], **TRANS[room_id]}})
    else:
        outro += LAST_FADE
        end.append({"end_level": "prologue_party"})
    c = {"format": "shadows2d.cinematic/1", "id": id_, "title": id_.replace('_', ' '), "room": room_id, "portraits": False,
         "skippable": True, "actors": {"hero": {"ref": "hero"}}, "intro": [{"letterbox": True}, *intro_pre, *intro], "outro": outro, "end": end, "skip_end": SKIP_HISTORY if room_id in HISTORY else SKIP,
         "_notes": notes + f" Skip (hold Esc/Tab/I or the on-screen button) jumps to {'haven_morning' if room_id in HISTORY else 'prologue_party'}."}
    if dlg:
        c["dialogue"] = dlg
    if cues:
        c["cues"] = cues
    CINES.append(c)


def narr(id_, title, lines, notes="Approved narration (design/general_design_notes.md, Opening cinematic)."):
    DLG.append(dialogue(id_, title, [("narrator", [l]) for l in lines], notes))
    return id_


SHOTS = [  # (room id, name, plate)
    ("op_elysium", "Elysium before the fall", SRC + "elysium_before_fall.webp"),
    ("op_fall", "The fall of Elysium", SRC + "elysium_fall.webp"),
    ("op_hall", "Imperial victory hall", SRC + "imperial_victory_hall.webp"),
    ("op_haven", "Haven in hiding", SRC + "dusk_sky.webp"),
    ("op_project", "The Project", SRC + "project_corridor.webp"),
    ("op_alarm", "Alex's alarm", SRC + "alex_alarm_bedroom.webp"),
    ("op_phone", "Alex's phone", SRC + "alex_phone_closeup.webp"),
    ("op_waiting", "Evan waits", SRC + "evan_waiting.webp"),
    ("op_emerges", "Alex emerges", SRC + "alex_emerges.webp"),
    ("op_walk", "Morning walk", SRC + "evan_alex_morning_walk_final.webp"),
    ("op_skatepark", "Afternoon: skatepark", EXT + "opening_skatepark.webp"),
    ("op_sunset", "Sunset: overlook", EXT + "opening_sunset_sketch.webp"),
    ("op_evening", "Evening: approach to the party", EXT + "opening_evening_party.webp"),
]
# Runtime lighting for painted shots (LightFX, design/rules/room-lighting.md). The plates carry baked light, so the
# background takes little of it; what it adds is emissive glow, cold dust and a scriptable emergency preset. DRAFT values.
LIGHTING = {
    "op_project": {
        "ambient": "#b8c8dc", "influence": {"background": 0.4, "characters": 1, "props": 1, "foreground": 0.3},
        "sources": [
            {"id": "ceiling_near", "at": {"x": 94.1, "y": 300, "h": 283.9}, "radius": 120, "color": "#f2f8ff", "intensity": 0.3, "flicker": {"amount": 0.05, "speed": 4}},
            {"id": "ceiling_mid", "at": {"x": 51.1, "y": 300, "h": 198.6}, "radius": 80, "color": "#f2f8ff", "intensity": 0.25},
            {"id": "surgical_lamp", "at": {"x": 533.9, "y": 300, "h": 219.1}, "radius": 140, "color": "#fff6e0", "intensity": 0.35, "shape": "cone", "direction": 90, "angle": 70},
            {"id": "tube_a", "at": {"x": 278.2, "y": 300, "h": 212.3}, "radius": 90, "color": "#6ff4ff", "intensity": 0.28},
            {"id": "tube_b", "at": {"x": 155.5, "y": 300, "h": 171.4}, "radius": 60, "color": "#6ff4ff", "intensity": 0.22},
            {"id": "alarm_a", "at": {"x": 150, "y": 300, "h": 250}, "radius": 260, "color": "#ff2a20", "intensity": 0.9, "enabled": False, "pulse": {"period": 1.1, "amount": 0.85, "wave": "square"}},
            {"id": "alarm_b", "at": {"x": 520, "y": 300, "h": 250}, "radius": 260, "color": "#ff2a20", "intensity": 0.9, "enabled": False, "pulse": {"period": 1.1, "amount": 0.85, "phase": 3.14, "wave": "square"}}],
        "emissive": [
            {"id": "tube_a_glow", "at": {"x": 278.2, "y": 300, "h": 212.3}, "color": "#6ff4ff", "radius": 16, "intensity": 0.45, "pulse": {"period": 3.2, "amount": 0.15}},
            {"id": "tube_b_glow", "at": {"x": 155.5, "y": 300, "h": 171.4}, "color": "#6ff4ff", "radius": 11, "intensity": 0.4},
            {"id": "tube_c_glow", "at": {"x": 100.9, "y": 300, "h": 144.1}, "color": "#6ff4ff", "radius": 8, "intensity": 0.35},
            {"id": "monitor", "at": {"x": 431.6, "y": 300, "h": 163.2}, "color": "#4fffd0", "radius": 12, "intensity": 0.35, "pulse": {"period": 1.0, "amount": 0.2}},
            {"id": "surgical_core", "at": {"x": 533.9, "y": 300, "h": 219.1}, "color": "#fff4dc", "radius": 14, "intensity": 0.55}],
        "atmosphere": {"dust": {"count": 30, "color": "#e6f4ff", "size": 1.1, "speed": 3, "alpha": 0.35, "lit": True},
                       "gradient": {"top": "#0a1420", "top_alpha": 0.18, "bottom": "#000000", "bottom_alpha": 0.1}},
        "presets": {"emergency": {"ambient": "#6a5f66", "influence": {"background": 0.85},
                                  "lights": {"alarm_a": {"on": True}, "alarm_b": {"on": True}, "ceiling_near": {"intensity": 0.05}, "ceiling_mid": {"intensity": 0.05}},
                                  "notes": "scriptable emergency lighting: {\"lighting\": {\"preset\": \"emergency\", \"t\": 0.4}}"}},
        "notes": "Sterile, cold, harsh; the plate's own light is kept (background influence 0.3). DRAFT values for author review."},
}
NXT = {SHOTS[i][0]: (SHOTS[i + 1][0], 'cine_' + SHOTS[i + 1][0]) for i in range(len(SHOTS) - 1)}
PROPS = {
    "op_elysium": [prop("smoke_edge", "op_plume_small", 210, 520, 120, 92, ambient_motion={"range_x": 6, "period_s": 30, "bob": 0.6}),
                   prop("smoke_edge_b", "op_bank_light", 1460, 560, 50, 26, ambient_motion={"range_x": 30, "period_s": 60, "bob": 0})],
    "op_fall": [prop("dragon_far", "op_dragon_0", 1100, 170, 34, 60, anims={"fly": {"frames": [f"op_dragon_{i}" for i in range(6)], "fps": 7}}, anim="fly",
                     ambient_motion={"range_x": 300, "period_s": 220, "phase": 1.57, "bob": 2}),
                prop("dragon_mid", "op_dragon_0", 1350, 250, 60, 60, anims={"fly": {"frames": [f"op_dragon_{i}" for i in range(6)], "fps": 8}}, anim="fly", anim_phase=0.3,
                     ambient_motion={"range_x": 420, "period_s": 200, "phase": 1.9, "bob": 3}),
                prop("dragon_near", "op_dragon_0", 1600, 120, 110, 60, anims={"fly": {"frames": [f"op_dragon_{i}" for i in range(6)], "fps": 9}}, anim="fly", anim_phase=0.6,
                     ambient_motion={"range_x": 620, "period_s": 160, "phase": 2.2, "bob": 4}),
                prop("smoke_bank", "op_bank_heavy", 520, 640, 120, 64, ambient_motion={"range_x": 40, "period_s": 50, "bob": 0.5})],
    "op_haven": [prop("haven_city", "op_haven_isolated", 836, 720, 470, 378, atlas="opening_backdrops_atlas"),
                 prop("cloud_far", "op_cloud_far", 836, 470, 90, 74, atlas="opening_backdrops_atlas", ambient_motion={"range_x": 40, "period_s": 90, "bob": 0}),
                 prop("cloud_mid", "op_cloud_mid", 836, 760, 150, 121, atlas="opening_backdrops_atlas", ambient_motion={"range_x": 70, "period_s": 70, "phase": 1, "bob": 0}),
                 prop("cloud_near", "op_cloud_near", 836, 941, 220, 163, atlas="opening_backdrops_atlas", ambient_motion={"range_x": 110, "period_s": 60, "phase": 2, "bob": 0})],
    "op_project": [prop("second_shadow", "op_second_shadow_0", 1300, 500, 130, 190, anims={"rise": {"frames": [f"op_second_shadow_{i}" for i in range(6)], "fps": 1.1, "mode": "once"}},
                        **{"if": {"flag": "op_shadow_seen"}}),
                   prop("monitor_screen", "op_monitor_0", 1096, 418, 72, 190, anims={
                       "steady": {"frames": ["op_monitor_0", "op_monitor_1"], "fps": 1.2},
                       "impossible": {"frames": ["op_monitor_0", "op_monitor_1", "op_monitor_2", "op_monitor_3", "op_monitor_1"], "fps": 1.0, "mode": "once"},
                       "last": {"frames": ["op_monitor_1", "op_monitor_4"], "fps": 1.2, "mode": "once"}}, anim="steady")],
    "op_alarm": [prop("alarm_arm", "op_alarm_reach_0", 760, 790, 560, 256, anims={"reach": {"frames": [f"op_alarm_reach_{i}" for i in range(6)], "fps": 2.4, "mode": "once"}},
                      **{"if": {"flag": "op_alarm_reach"}})],
    "op_walk": [prop("kiosk_poster", "op_recruitment_poster", 1475, 582, 404, 420, atlas="opening_backdrops_atlas")],
}
PA = lambda i, a: {"prop_anim": {"id": i, "anim": a}}
PHONE = {"quad": [[420.4, 55.5], [642.3, 53.2], [629.2, 430.7], [419.3, 430.7]], "time": "07:01", "contact": "Evan",
         "messages": [{"from": "in", "text": "You awake?", "at": 0.6}, {"typing": "out", "at": 1.8, "until": 3.2}, {"from": "out", "text": "unfortunately", "at": 3.2}]}

for rid, name, plate in SHOTS:
    trig = []
    if rid == "op_elysium":
        trig = [{"id": "opening_start", "on": "enter", "once": True, "area": {"x": 0, "y": 300, "w": 9999, "h": 40},
                 "effects": [{"fade": {"to": 1, "duration": 0}}, {"cinematic": "cine_op_elysium"}]}]   # the first shot opens from black itself
    ROOMS.append(room(rid, name, plate, PROPS.get(rid, ()), trig))

cine("cine_op_elysium", "op_elysium", [shot(836, 470), shot(836, 450, 1.06, move=14), {"fade": {"to": 0, "duration": 2.0}}],
     narr("op_narr_elysium", "Elysium", ["Fifteen years ago, the Great War brought an end to Elysium."]), outro=[{"hold": 1.2}], nxt=NXT["op_elysium"], intro_pre=[{"hold": 0.4}],
     notes="BG-001: slow push; drifting smoke at the edges (the plate's own smoke stays static).")
cine("cine_op_fall", "op_fall", [shot(836, 470), shot(900, 470, 1.06, move=14)],
     narr("op_narr_fall", "The fall", ["Its towers fell. Its people scattered. The Empire declared its victory."]), outro=[{"hold": 1.4}], nxt=NXT["op_fall"],
     notes="BG-002: dragons at three depths, a drifting smoke bank. District lights-off masks are pending (visual debt).")
cine("cine_op_hall", "op_hall", [shot(836, 470), shot(836, 440, 1.08, move=14)],
     narr("op_narr_hall", "The Empire", ["And in the years that followed, victory became certainty."]), outro=[{"hold": 1.2}], nxt=NXT["op_hall"],
     notes="BG-003: slow push. Candle flicker and banner sway not staged (the plate's banners are baked; op_banner_* stays in the library).")
cine("cine_op_haven", "op_haven", [shot(836, 470), {"hold": 1.0}, shot(836, 470, 1.05, move=12)],
     narr("op_narr_haven", "Haven", ["But Elysium’s survivors had built a refuge. Hidden beyond the Empire’s reach, Haven waited."]), outro=[{"hold": 1.4}], nxt=NXT["op_haven"],
     notes="BG-004: dusk sky plate, isolated Haven, three drifting cloud strips (far / mid / near). haven_reveal_reference stays reference only.")
cine("cine_op_project", "op_project", [shot(836, 470), shot(1120, 420, 1.2, move=10)],
     narr("op_narr_project", "The Project", ["They studied. They rebuilt. And where others had forbidden inquiry, they continued.", "They would be ready for the next war."]),
     cues={"n0": [{"effects": [PA("monitor_screen", "steady")]}],
           "n1": [{"effects": [PA("monitor_screen", "impossible"), {"set_flag": "op_shadow_seen"}, PA("second_shadow", "rise")]}, {"hold": 3.2}]},
     outro=[{"effects": [PA("monitor_screen", "last")]}, {"hold": 1.8}, {"effects": [{"fade": {"to": 1, "duration": 0}}]}, {"hold": 0.6}],
     nxt=NXT["op_project"],
     notes="BG-005: push in to the observation window; the monitor overlay sits on the visible screen (flat fit, not perspective-mapped), the second shadow rises behind the glass while the patient stays still, one last irregular pulse, then a hard cut to black. Red tube flow is pending (visual debt).")
cine("cine_op_alarm", "op_alarm", [shot(836, 470), {"hold": 0.8}, {"effects": [{"set_flag": "op_alarm_reach"}, PA("alarm_arm", "reach")]}, {"hold": 2.6},
                                   {"effects": [{"clear_flag": "op_alarm_reach"}]}, {"hold": 0.6}], nxt=NXT["op_alarm"],
     notes="Alex's hand reaches from the blankets and silences the 07:00 alarm (contact on the fourth key), then withdraws.")
cine("cine_op_phone", "op_phone", [shot(836, 470), {"effects": [{"phone": PHONE}]}, {"hold": 4.6}], nxt=NXT["op_phone"],
     notes="Runtime phone UI inside the blank held-phone close-up: Evan 'You awake?', typing, Alex 'unfortunately' (lowercase).")
DLG.append(dialogue("op_waiting", "Evan waits", [("evan", ["You said you were ready."])], "Approved line (design/general_design_notes.md)."))
cine("cine_op_waiting", "op_waiting", [shot(836, 470), {"hold": 1.2}], "op_waiting", outro=[{"hold": 0.4}], nxt=NXT["op_waiting"],
     notes="Painted composite: Evan waiting outside.")
DLG.append(dialogue("op_emerges", "Alex emerges", [("alex", ["I am ready. Look at me. Dressed and everything."])], "Approved line (design/general_design_notes.md)."))
cine("cine_op_emerges", "op_emerges", [shot(836, 470), {"hold": 0.8}], "op_emerges", outro=[{"hold": 0.8}], nxt=NXT["op_emerges"],
     notes="Painted composite: Alex emerges tugging his hoodie.")
cine("cine_op_walk", "op_walk", [shot(700, 470), {"hold": 2.0}, shot(1300, 420, 1.35, move=5, wait=True), {"hold": 2.6}], nxt=NXT["op_walk"],
     notes="Final morning walk (clean-shaven 19-year-old Evan); the camera shifts to the kiosk, where the recruitment poster fills the blank screen. The poster's science graphic is not the canonical emblem (pending).")
DLG.append(dialogue("op_skatepark", "Skatepark", [("alex", ["Yo! Tell me you saw that."]), ("evan", ["I saw the other six attempts, too."]), ("alex", ["Those don't count."]), ("evan", ["Of course not."])], PROPOSED))
cine("cine_op_skatepark", "op_skatepark", [shot(836, 470), shot(836, 450, 1.05, move=10)], "op_skatepark", outro=[{"hold": 1.0}], nxt=NXT["op_skatepark"],
     notes="Afternoon skatepark (extension). The plate shows the airborne moment; the landing is implied.")
DLG.append(dialogue("op_sunset", "Sunset overlook", [("alex", ["Dude, that's sick."]), ("evan", ["It's not finished."]), ("alex", ["Never is, according to you."]),
                                                       ("alex", ["You still coming to Walt's tonight?"]), ("evan", ["Yeah. Might as well."]), ("alex", ["Sweet."])], PROPOSED))
cine("cine_op_sunset", "op_sunset", [shot(836, 470), {"hold": 2.0}], "op_sunset", cues={"n3": [{"hold": 1.6}]}, outro=[{"hold": 1.2}], nxt=NXT["op_sunset"],
     notes="Sunset overlook (extension): Evan sketches the skyline; a quiet beat before the party question.")
DLG.append(dialogue("op_evening", "Approach to the party", [("evan", ["You're not making me carry you home again."]), ("alex", ["That happened like, once."]), ("evan", ["Three times."]),
                                                              ("alex", ["Damn. You're keeping track?"]), ("evan", ["Someone has to."])], PROPOSED))
cine("cine_op_evening", "op_evening", [shot(836, 470), shot(836, 440, 1.06, move=12)], "op_evening", outro=[{"hold": 1.0}], nxt=None,
     notes="Evening approach (extension); fades into prologue_party already underway (a fresh start: Alex only, drunk, its own intro).")

level = {"format": "shadows2d.level/1", "id": "opening", "title": "Opening", "order": "0", "status": "draft",
         "summary": "New-game opening reel: Elysium's fall, the Empire, Haven, the Project; then Alex's alarm, Evan's text, the morning walk past the recruitment poster, and the day up to Walt's party.",
         "goal": None,
         "player": {"party": ["alex"], "hero": "alex", "start_room": "op_elysium", "start_spawn": "start",
                    "disabled": ["attack", "offense", "board", "dash", "powers"], "hud": False,
                    "entry_from": {"haven_morning": {"room": "op_alarm", "spawn": "start", "cinematic": "cine_op_alarm"}}},
         "end": {"title": "Opening", "text": "(Fallback only: the opening hands over to the Prologue.)"},
         "rooms": ROOMS,
         "notes": "Non-interactive reel (tools/layout_opening.py). Hands over to prologue_party as a fresh start, so the prologue's own intro, starting conditions, flags and inventory are exactly those of the Prologue button. No marks, items, flags or saves carry over. Skippable from every shot."}

if __name__ == '__main__':
    (OUT / 'dialogue').mkdir(parents=True, exist_ok=True); (OUT / 'cinematics').mkdir(exist_ok=True)
    import sys as _sys; _sys.path.insert(0, str(Path(__file__).resolve().parent))
    from generated_guard import Guard  # ownership: never overwrite hand edits (tools/generated_guard.py)
    G = Guard(__file__)
    G.prune(list((OUT / 'dialogue').glob('*.json')) + list((OUT / 'cinematics').glob('*.json')))
    G.write(OUT / 'opening.level.json', level, indent=1)
    for d in DLG:
        G.write(OUT / 'dialogue' / f"{d['id']}.dialogue.json", d, indent=1)
    for c in CINES:
        G.write(OUT / 'cinematics' / f"{c['id']}.cinematic.json", c, indent=1)
    G.finish()
    print(f"opening: {len(ROOMS)} rooms, {len(DLG)} dialogues, {len(CINES)} cinematics")
