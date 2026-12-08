"""Staging for tools/layout_steamworks_cinematic.py: actor marks, animated additions and the scripted shots.

Painted-room coordinates: a painting of source height H_px drawn at JSON height h maps source pixel (px, py) to JSON
(px * h / H_px, top + py * h / H_px). Character scales come from painted objects of known size (railings ~0.63 of a
person, turnstiles, planters), see design/levels/haven_art_2026-12-04/INTEGRATION.md.
Animated additions only sit in free areas above the painted foreground railings (they draw over the painting), on the
wall layer: crane trolleys traverse with their hook and swaying load, arms cycle their four states, steam and Aether
pulse, sparks and Aether draw additively. No dialogue exists for these scenes: beats are timed key poses.
"""
import json
from pathlib import Path

FLAGS = [("stw_skyrail_seen", "Skyrail ride to the Steamworks played (cinematic)"),
         ("stw_station_seen", "Steamworks station shot played"),
         ("stw_entrance_seen", "Steamworks entrance shot played"),
         ("stw_hallway_seen", "Observation hallway tracking shot played"),
         ("stw_balcony_rear", "Balcony: the pair has turned to the railing (rear-view composite shown)"),
         ("stw_balcony_seen", "Steamworks balcony scene finished")]


class Plate:
    def __init__(self, h_json, h_px, top=29):
        self.s, self.top = h_json / h_px, top

    def x(self, px): return round(px * self.s, 2)
    def y(self, py): return round(self.top + py * self.s, 2)


def npc(id_, char, x, y, face='right', anim='idle', name=None, scale=1.45, **k):
    return {"id": id_, "character": char, "name": name or "Steamworks", "pos": {"x": x, "y": y}, "facing": face, "anim": anim, "scale": scale, **k}


def wall(id_, sprite, x, y, **k):
    atlas = 'steamworks_fx_atlas' if sprite.startswith('stw_fx') else 'steamworks_kit_atlas'
    return {"id": id_, "sprite": sprite, "atlas": atlas, "layer": "wall", "pos": {"x": x, "y": y}, "solid": False, **k}


def fx_anim(kind, fps=6, mode='loop', hold=0.0, n=6):
    return {"loop": {"frames": [f"stw_fx_{kind}_{i}" for i in range(n)], "fps": fps, "mode": mode, **({"hold_s": hold} if hold else {})}}


def machine_anim(kind, fps=1.2, mode='pingpong'):
    return {"work": {"frames": [f"stw_{kind}_{i}" for i in range(4)], "fps": fps, "mode": mode}}


def crane(prefix, P, x_px, rail_py, range_px, period, load='load_crate_small', phase=0.0, scale=.5):
    """Trolley + hook + load moving together along a painted gantry (one ambient motion), the load swinging slightly."""
    am = {"range_x": round(range_px * P.s, 2), "period_s": period, "phase": phase}
    x, y = P.x(x_px), P.y(rail_py)
    return [wall(f"{prefix}_trolley", "stw_crane_trolley_b", x, y, scale=scale, ambient_motion=am),
            wall(f"{prefix}_hook", "stw_crane_hook_small", x, round(y + 14 * scale, 2), scale=scale, ambient_motion={**am, "sway": .04, "sway_rate": 1.7, "pivot": "top"}),
            wall(f"{prefix}_load", f"stw_crane_{load}", x, round(y + 30 * scale, 2), scale=scale, ambient_motion={**am, "sway": .05, "sway_rate": 1.7, "pivot": "top"})]


def trigger(id_, flag, cine, room):
    return {"id": id_, "area": {"x": 0, "y": room["floor"]["top"] - 40, "w": room["size"]["w"], "h": 200}, "if": {"not_flag": flag},
            "effects": [{"cinematic": cine}], "notes": "cutscene: starts as soon as the hidden hero arrives (after the previous room's fade)"}


def stage(rooms):
    train, station, entrance, hallway, balcony = rooms
    for n in train["npcs"]:
        if n["id"] == "conductor":
            n["pos"]["x"] = round(905 / 4 / (220 / 150), 2)
    train["triggers"] = [trigger("start_skyrail", "stw_skyrail_seen", "steamworks_skyrail", train)]
    train["exits"] = []
    # ---- station (1672 x 941 at h 360): pair walks from the platform to the turnstiles; commuters about
    S = Plate(360, 941)
    station["npcs"] = [npc("evan_chuck", "pair_stw_walk", S.x(1420), 331, face="left", anim="walk0", name="Evan", scale=1.45),
                       npc("stn_commuter_a", "resident_headphones", S.x(980), 300, face="left", anim="walk", name="Commuter", wander=60),
                       npc("stn_commuter_b", "resident_umbrella", S.x(1180), 318, face="right", anim="walk", name="Commuter", wander=80),
                       npc("stn_commuter_c", "resident_student", S.x(300), 296, face="right", name="Commuter"),
                       npc("stn_engineer", "stw_overseer_a", S.x(1080), 290, face="left", name="Steamworks overseer")]
    station["props"] = [wall("stn_platform_steam", "stw_fx_steam_0", S.x(1560), S.y(760), scale=.9, alpha=.7, anims=fx_anim("steam", 5, hold=1.2), anim="loop")]
    station["triggers"] = [trigger("start_station", "stw_station_seen", "steamworks_station", station)]
    # ---- entrance (1672 x 941): pair crosses to the gate; an overseer at the gate, steam inside the hall
    E = Plate(360, 941)
    entrance["npcs"] = [npc("evan_chuck", "pair_stw_walk", E.x(260), 336, anim="walk0", name="Evan", scale=1.5),
                        npc("ent_overseer", "stw_overseer_b", E.x(1560), 330, face="left", name="Steamworks overseer", scale=1.5),
                        npc("ent_tech", "stw_technician_a", E.x(1700 - 80), 340, face="left", name="Technician", scale=1.5)]
    entrance["props"] = [wall("ent_hall_steam", "stw_fx_steam_2", E.x(1190), E.y(760), scale=.7, alpha=.75, anims=fx_anim("steam", 4, hold=1.6), anim="loop", anim_phase=.6),
                         wall("ent_hall_aether", "stw_fx_aether_current_2", E.x(1350), E.y(470), scale=.6, blend="lighter", anims=fx_anim("aether_current", 6), anim="loop")]
    entrance["triggers"] = [trigger("start_entrance", "stw_entrance_seen", "steamworks_entrance", entrance)]
    # ---- observation hallway (2172 x 724 at h 300): tracking shot left to right
    H = Plate(300, 724)
    hallway["floor"] = {"top": H.y(560), "bottom": H.y(700), "walk_padding": 0}
    hallway["npcs"] = [npc("evan_chuck", "pair_stw_walk", H.x(140), H.y(640), anim="walk0", name="Evan", scale=1.3),
                       npc("hall_tech", "stw_technician_b", H.x(1500), H.y(610), face="left", anim="idle", name="Technician", scale=1.3),
                       npc("hall_overseer", "stw_overseer_a", H.x(1880), H.y(625), face="left", name="Steamworks overseer", scale=1.3)]
    hallway["props"] = (crane("hall_crane", H, 760, 214, 230, 18, load="load_crate_small", scale=.42)
                        + [wall("hall_arm", "stw_welding_0", H.x(1110), H.y(388), scale=.42, anims=machine_anim("welding", 1.4), anim="work"),
                           wall("hall_arm_sparks", "stw_fx_welding_sparks_0", H.x(1150), H.y(360), scale=.55, blend="lighter", anims=fx_anim("welding_sparks", 9, hold=1.0), anim="loop"),
                           wall("hall_steam_a", "stw_fx_steam_1", H.x(330), H.y(380), scale=.7, alpha=.75, anims=fx_anim("steam", 4, hold=1.3), anim="loop"),
                           wall("hall_steam_b", "stw_fx_steam_3", H.x(1610), H.y(360), scale=.7, alpha=.7, anims=fx_anim("steam", 4, hold=1.8), anim="loop", anim_phase=1.1),
                           wall("hall_steam_c", "stw_fx_steam_2", H.x(1905), H.y(390), scale=.6, alpha=.7, anims=fx_anim("steam", 4, hold=1.0), anim="loop", anim_phase=2.2),
                           wall("hall_aether_a", "stw_fx_aether_current_1", H.x(1700), H.y(170), scale=.8, blend="lighter", anims=fx_anim("aether_current", 6), anim="loop",
                                ambient_motion={"pulse": .35, "period_s": 3.2}),
                           wall("hall_aether_b", "stw_fx_aether_current_3", H.x(2010), H.y(175), scale=.8, blend="lighter", anims=fx_anim("aether_current", 5), anim="loop",
                                anim_phase=.5, ambient_motion={"pulse": .3, "period_s": 4.1, "phase": 1.3})])
    hallway["triggers"] = [trigger("start_hallway", "stw_hallway_seen", "steamworks_hallway", hallway)]
    # ---- balcony (1774 x 887 at h 340): dialogue key poses, then the rear-view composite at the railing and a pullback
    B = Plate(340, 887)
    balcony["floor"] = {"top": B.y(712), "bottom": B.y(870), "walk_padding": 0}
    rail_base = B.y(718)
    balcony["npcs"] = [npc("evan_chuck", "pair_stw_talk_a", B.x(880), B.y(790), anim="chuck_gestures", name="Evan", scale=1.5, **{"if": {"not_flag": "stw_balcony_rear"}}),
                       npc("evan_chuck_rear", "pair_stw_rear", B.x(880), rail_base, anim="rear0", name="Evan", scale=1.62, **{"if": {"flag": "stw_balcony_rear"}},
                           notes="rear-view composite: its baked railing (scaled to the painted rail height) stands on the painted rail base; lantern posts at both ends cover the joins")]
    balcony["props"] = (crane("bal_crane", B, 720, 330, 150, 22, load="load_crate_small", scale=.33, phase=1.0)
                        + [wall("bal_arm", "stw_precision_assembly_0", B.x(760), B.y(500), scale=.33, anims=machine_anim("precision_assembly", 1.1), anim="work"),
                           wall("bal_molten", "stw_fx_molten_metal_0", B.x(352), B.y(520), scale=.45, anims=fx_anim("molten_metal", 7), anim="loop"),
                           wall("bal_steam_a", "stw_fx_steam_1", B.x(290), B.y(260), scale=.6, alpha=.7, anims=fx_anim("steam", 4, hold=1.5), anim="loop"),
                           wall("bal_steam_b", "stw_fx_steam_2", B.x(1240), B.y(470), scale=.6, alpha=.7, anims=fx_anim("steam", 4, hold=1.1), anim="loop", anim_phase=1.4),
                           wall("bal_steam_c", "stw_fx_steam_3", B.x(1560), B.y(560), scale=.65, alpha=.7, anims=fx_anim("steam", 4, hold=2.0), anim="loop", anim_phase=.7),
                           wall("bal_aether_a", "stw_fx_aether_current_2", B.x(1470), B.y(130), scale=.7, blend="lighter", anims=fx_anim("aether_current", 6), anim="loop",
                                ambient_motion={"pulse": .35, "period_s": 3.6}),
                           wall("bal_aether_b", "stw_fx_aether_current_1", B.x(1060), B.y(430), scale=.5, blend="lighter", anims=fx_anim("aether_current", 5), anim="loop",
                                anim_phase=.8, ambient_motion={"pulse": .3, "period_s": 2.9, "phase": .9})])
    balcony["triggers"] = [trigger("start_balcony", "stw_balcony_seen", "steamworks_balcony", balcony)]
    for r in rooms:
        r.setdefault("exits", [])


def go_next(room, fade=0.9):
    return {"script": [{"fade": {"to": 1, "duration": fade}}, {"wait": fade}, {"go": {"room": room, "spawn": "start"}}, {"fade": {"to": 0, "duration": 1.0}}, {"wait": .25}]}


def pose(atlas, frames, fps=None, once=False):
    P = {"atlas": atlas, "frames": [f"{atlas}__{f}" for f in frames]}
    if fps: P["fps"] = fps
    if once: P["once"] = True
    return P


WALK = ["walk0", "walk1", "walk2", "walk3", "walk4", "walk5"]
NOTE = ("Timed key poses: no authored dialogue exists for this scene yet. Add \"dialogue\" + \"cues\" (design/rules/cinematics.md) to "
        "stage the conversation on these poses.")


def write_cinematics(root):
    d = root / "content/levels/level1_errand/cinematics"
    T = "pair_evan_chuck_train"
    C = []
    C.append({"format": "shadows2d.cinematic/1", "id": "steamworks_skyrail", "title": "Skyrail to the Steamworks", "room": "steamworks_train", "portraits": False,
              "_notes": "Evan (hungover) and Chuck (engaged) on the Skyrail. Six approved seated key poses. " + NOTE,
              "actors": {"pair": {"ref": "npc", "npc": "evan_chuck_seated"}},
              "poses": {n: pose(T, [n]) for n in ["quiet_hangover", "chuck_explains", "evan_headache", "evan_responds", "evan_withdraws", "shared_silence"]},
              # Phase 5: the approved fixed-duration sequence as tracks (same shots, poses, holds and timings; tools/cinefx.py compiles it)
              "timeline": {"_notes": "Phase 5 migration: the approved fixed-duration sequence as tracks (same shots, poses, holds and timings). Visual sequence only: no player input.",
                           "tracks": [
                  {"id": "env", "kind": "environment", "clips": [{"id": "bars_in", "at": 0, "step": {"letterbox": True}}]},
                  {"id": "camera", "kind": "camera", "clips": [{"id": "wide", "at": 0, "dur": 2.4, "step": {"shot": {"x": 142, "y": 190, "h": 40, "zoom": 2}}}, {"id": "push_in", "at": 2.4, "dur": 2.2, "step": {"shot": {"x": 95, "y": 191, "h": 26, "zoom": 3, "move": 2.2, "ease": "smooth", "wait": True}}}, {"id": "pull_out", "at": 16.8, "dur": 2.0, "step": {"shot": {"x": 142, "y": 190, "h": 40, "zoom": 2, "move": 2.0, "wait": True}}}]},
                  {"id": "pair", "kind": "actor", "clips": [{"id": "p_quiet", "at": 0, "dur": 5.8, "step": {"pose": {"actor": "pair", "pose": "quiet_hangover"}}}, {"id": "p_explains", "at": 5.8, "dur": 2.6, "step": {"pose": {"actor": "pair", "pose": "chuck_explains"}}}, {"id": "p_headache", "at": 8.4, "dur": 2.2, "step": {"pose": {"actor": "pair", "pose": "evan_headache"}}}, {"id": "p_responds", "at": 10.6, "dur": 2.4, "step": {"pose": {"actor": "pair", "pose": "evan_responds"}}}, {"id": "p_withdraws", "at": 13.0, "dur": 2.2, "step": {"pose": {"actor": "pair", "pose": "evan_withdraws"}}}, {"id": "p_silence", "at": 15.2, "dur": 8.0, "step": {"pose": {"actor": "pair", "pose": "shared_silence"}}}]},
                  {"id": "world", "kind": "gameplay", "clips": [{"id": "train_slows", "at": 18.8, "dur": 3.0, "step": {"effects": [{"background_speed": {"target": 0, "duration": 3.0}}]}}, {"id": "door_opens", "at": 21.8, "step": {"effects": [{"prop_anim": {"id": "carriage_door", "anim": "open"}}]}}, {"id": "tail", "at": 21.8, "step": {"hold": 1.4}}]}],
                           "markers": {"push_in": 2.4, "arrival": 18.8}},
              "outro": [], "end": [{"set_flag": "stw_skyrail_seen"}, go_next("steamworks_station")]})
    W = "pair_stw_walk"
    C.append({"format": "shadows2d.cinematic/1", "id": "steamworks_station", "title": "Steamworks station", "room": "steamworks_station", "portraits": False,
              "_notes": "Wide establishing shot: reliefs and flag; the pair crosses from the platform to the turnstiles. " + NOTE,
              "actors": {"pair": {"ref": "npc", "npc": "evan_chuck"}}, "poses": {"walk": pose(W, WALK, fps=5), "stand": pose(W, ["walk2"])},
              # Phase 5: the approved intro is the approach_and_hold template (content/cinematic_templates/) with these parameters
              "template": "approach_and_hold", "params": {"actor": "pair", "walk_pose": "walk", "stand_pose": "stand", "face": "left", "shot_x": 320, "shot_y": 300, "shot_h": 120, "zoom": 1, "to_x": 330, "to_y": 326, "t": 9.0, "hold": 0.8},
              "outro": [], "end": [{"set_flag": "stw_station_seen"}, go_next("steamworks_entrance")],
              "_template_note": "Phase 5 migration: the approved intro is the approach_and_hold template with these parameters (identical steps); end effects stay here."})
    C.append({"format": "shadows2d.cinematic/1", "id": "steamworks_entrance", "title": "Steamworks entrance", "room": "steamworks_entrance", "portraits": False,
              "_notes": "Paired walk to the gate, then a slow push in on the industrial hall. " + NOTE,
              "actors": {"pair": {"ref": "npc", "npc": "evan_chuck"}}, "poses": {"walk": pose(W, WALK, fps=5), "stand": pose(W, ["walk2"])},
              "intro": [{"letterbox": True}, {"pose": {"actor": "pair", "pose": "walk"}},
                        {"shot": {"x": 320, "y": 300, "h": 120, "zoom": 1}},
                        {"move": {"actor": "pair", "x": 390, "y": 330, "t": 5.0}},
                        {"pose": {"actor": "pair", "pose": "stand"}},
                        {"shot": {"x": 460, "y": 300, "h": 120, "zoom": 2, "move": 3.5, "ease": "smooth", "wait": True}}, {"hold": 1.5},
                        {"pose": {"actor": "pair", "pose": "walk"}}, {"move": {"actor": "pair", "x": 470, "y": 300, "t": 2.4}}],
              "outro": [], "end": [{"set_flag": "stw_entrance_seen"}, go_next("steamworks_hallway")]})
    H = Plate(300, 724)
    C.append({"format": "shadows2d.cinematic/1", "id": "steamworks_hallway", "title": "Observation hallway", "room": "steamworks_hallway", "portraits": False,
              "_notes": "Lateral tracking shot across the ultrawide hallway (source 3:1 kept whole; the camera crops it). " + NOTE,
              "actors": {"pair": {"ref": "npc", "npc": "evan_chuck"}}, "poses": {"walk": pose(W, WALK, fps=5), "stand": pose(W, ["walk0"])},
              "intro": [{"letterbox": True}, {"pose": {"actor": "pair", "pose": "walk"}},
                        {"shot": {"x": H.x(560), "y": H.y(640), "h": 110, "zoom": 1}},
                        {"shot": {"x": H.x(1600), "y": H.y(640), "h": 110, "zoom": 1, "move": 13.0}},
                        {"move": {"actor": "pair", "x": H.x(1560), "y": H.y(640), "t": 13.0}},
                        {"pose": {"actor": "pair", "pose": "stand"}}, {"hold": 1.2}],
              "outro": [], "end": [{"set_flag": "stw_hallway_seen"}, go_next("steamworks_balcony", 1.2)]})
    B = Plate(340, 887)
    A, Bb, R = "pair_stw_talk_a", "pair_stw_talk_b", "pair_stw_rear"
    poses = {n: pose(A, [n]) for n in ["chuck_gestures", "evan_listens", "chuck_explains", "evan_responds", "hand_on_shoulder", "outward_gaze"]}
    poses.update({n: pose(Bb, [n]) for n in ["contemplation", "vulnerability", "concern", "reassurance", "strained_smile", "shared_silence"]})
    poses.update({f"rear{i}": pose(R, [f"rear{i}"]) for i in range(6)})
    beats = [("chuck_gestures", 2.6), ("evan_listens", 2.2), ("chuck_explains", 2.8), ("evan_responds", 2.2), ("hand_on_shoulder", 2.6), ("outward_gaze", 2.2),
             ("contemplation", 2.4), ("vulnerability", 2.6), ("concern", 2.4), ("reassurance", 2.8), ("strained_smile", 2.2), ("shared_silence", 2.6)]
    intro = [{"letterbox": True}, {"shot": {"x": B.x(880), "y": B.y(790), "h": 70, "zoom": 2}}]
    for i, (p, s) in enumerate(beats):
        intro += [{"pose": {"actor": "pair", "pose": p}}, {"hold": s}]
        if i == 5:   # sheet B is the more vulnerable exchange: tighter, quieter framing
            intro.append({"shot": {"x": B.x(880), "y": B.y(790), "h": 60, "zoom": 3, "move": 2.5, "ease": "smooth", "wait": True}})
    intro += [{"effects": [{"fade": {"to": 1, "duration": .6}}]}, {"hold": .7}, {"effects": [{"set_flag": "stw_balcony_rear"}]},
              {"pose": {"actor": "rear", "pose": "rear0"}}, {"shot": {"x": B.x(880), "y": rail_y(B), "h": 70, "zoom": 2}},
              {"effects": [{"fade": {"to": 0, "duration": 1.0}}]}, {"hold": 1.6},
              {"pose": {"actor": "rear", "pose": "rear1"}}, {"hold": 2.4}, {"pose": {"actor": "rear", "pose": "rear2"}}, {"hold": 2.2},
              {"pose": {"actor": "rear", "pose": "rear3"}}, {"hold": 2.4}, {"pose": {"actor": "rear", "pose": "rear5"}}, {"hold": 1.2},
              {"shot": {"x": B.x(887), "y": B.y(560), "h": 300, "zoom": 1, "move": 9.0, "ease": "smooth", "wait": True}},
              {"pose": {"actor": "rear", "pose": "rear4"}}, {"hold": 3.0}]
    C.append({"format": "shadows2d.cinematic/1", "id": "steamworks_balcony", "title": "The balcony", "room": "steamworks_balcony", "portraits": False,
              "_notes": "Sheet A: enthusiastic discussion; sheet B: the vulnerable exchange (tighter framing, restrained motion). Then the rear-facing "
                        "pair at the railing and a slow pullback revealing the factory. " + NOTE,
              "actors": {"pair": {"ref": "npc", "npc": "evan_chuck"}, "rear": {"ref": "npc", "npc": "evan_chuck_rear"}}, "poses": poses,
              "intro": intro, "outro": [{"effects": [{"fade": {"to": 1, "duration": 1.6}}]}, {"hold": 1.7}],
              "end": [{"set_flag": "stw_balcony_seen"}, {"clear_flag": "stw_balcony_rear"}, {"end_level": "level3_arkham_park"}]})
    for c in C:
        G.write(d / f"{c['id']}.cinematic.json", c, indent=1)
    fp = root / "content/flags.json"
    F = json.loads(fp.read_text(encoding="utf-8"))
    have = {f["id"] for f in F["flags"]}
    for fid, meaning in FLAGS:
        if fid not in have:
            F["flags"].append({"id": fid, "set_in": "level1_errand", "meaning": meaning})
    G.write(fp, F, indent=1, owns=lambda k: k in {"flag:" + f for f, _ in FLAGS})


G = None   # set by tools/layout_steamworks_cinematic.py (tools/generated_guard.Guard)


def rail_y(B):
    return B.y(650)


def write_test_level(root, skyrail_room, train_cast):
    """test_skyrail: the reusable carriage by day and by night, with the Evan/Alex pair (Study journey staging)."""
    day = train_cast(skyrail_room("skyrail_day", name="Skyrail (day)"), "pair_evan_alex_train", "relaxed_pair")
    night = train_cast(skyrail_room("skyrail_night", night=True, name="Skyrail (night)"), "pair_evan_alex_train", "quiet_ride")
    for r, g in ((day, [0, 0]), (night, [1, 0])):
        r.pop("_door_height", None)
        for P in r["props"]:
            P["id"] = r["id"] + "_" + P["id"]
        r["style"]["grid"] = g
        r["hide_hero"] = True
        r["triggers"] = []
    day["exits"] = [{"id": "to_night", "area": {"x": day["size"]["w"] - 20, "y": 190, "w": 20, "h": 40}, "to_room": "skyrail_night", "to_spawn": "start", "kind": "edge"}]
    night["exits"] = [{"id": "to_day", "area": {"x": 0, "y": 190, "w": 20, "h": 40}, "to_room": "skyrail_day", "to_spawn": "start", "kind": "edge"}]
    L = {"format": "shadows2d.level/1", "id": "test_skyrail", "title": "Test: Skyrail day / night", "order": "test",
         "summary": "The reusable Skyrail carriage (2026-12-04 pack): day panorama, and night with the night panorama and runtime-tinted day parallax.",
         "goal": "Look at the carriage.", "player": {"party": ["evan"], "start_room": "skyrail_day", "start_spawn": "start", "disabled": ["attack", "dash", "board", "powers"]},
         "rooms": [day, night], "notes": "Generated by tools/layout_steamworks_cinematic.py."}
    p = root / "content/levels/test_skyrail"
    p.mkdir(parents=True, exist_ok=True)
    G.write(p / "test_skyrail.level.json", L, indent=1)
