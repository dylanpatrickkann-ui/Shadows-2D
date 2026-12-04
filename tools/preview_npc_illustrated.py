#!/usr/bin/env python3
"""In-game review captures for the illustrated Xeras and Dr. Sadem actors (real engine, headless Chrome).

    python tools/build_prototype.py
    python tools/preview_npc_illustrated.py [--only NAME ...] [--scale 1|2]

Stages Level 5's group-testing room through the engine and saves PNG/GIF captures plus close-ups of the focused actor
under art/sheets/xeras_sadem_review/. Uses the capture machinery of tools/preview_alex_illustrated.py.
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import preview_alex_illustrated as base  # noqa: E402

OUT = ROOT / 'art/sheets/xeras_sadem_review'
ROOM = ("startLevel('study');goRoom('group_testing',Object.keys(ROOMS.group_testing.spawns)[0]);"
        "flags('l5_group_entered');run(5);")
NPC = "room.npcs.find(q=>q.id==='{id}')"


def anim_frames(npc, anim, n, step, extra=''):
    """n captures of an NPC animation, `step` seconds apart, starting at the animation's first frame."""
    return [f"(()=>{{const n={NPC.format(id=npc)};{extra}n.anim='{anim}';n.animT=t-{i * step:.3f};return shot()}})()" for i in range(n)]


def near(npc, dx):
    return f"{{const n={NPC.format(id=npc)};p.x=n.x+{dx};p.z=n.z+4;p.face={-1 if dx > 0 else 1};snapCam()}}"


def shots():
    S = {}
    S['group_room'] = (ROOM + "focus=null;", ["shot()"])
    S['xeras_idle'] = (ROOM + near('xeras', -40) + "focus='xeras';", anim_frames('xeras', 'idle', 6, 1 / 4))
    S['xeras_talk'] = (ROOM + near('xeras', -40) + "focus='xeras';", anim_frames('xeras', 'talk', 6, 1 / 5))
    S['xeras_orders'] = (ROOM + near('xeras', -40) + "focus='xeras';", anim_frames('xeras', 'orders', 8, 1 / 6))
    S['xeras_walk'] = (ROOM + near('xeras', -40) + "focus='xeras';", anim_frames('xeras', 'walk', 8, 1 / 8, 'n.walking=true;'))
    S['xeras_eye_glow'] = (ROOM + near('xeras', -40) + "focus='xeras';runEffects([{intrusion:{kind:'eye_glow',npc:'xeras',alpha:.9,id:'rv'}}]);run(30);", ["shot()"])
    S['evan_beside_xeras'] = (ROOM + near('xeras', -30) + "focus='xeras';", ["shot()"])
    for anim, n, fps in [('idle', 6, 4), ('talk', 6, 6), ('glasses', 6, 5), ('clipboard', 6, 4), ('examine', 6, 3), ('lean', 2, 1), ('sleep', 6, 3)]:
        S[f'sadem_{anim}'] = (ROOM + near('sadem_woman', -40) + "focus='sadem_woman';", anim_frames('sadem_woman', anim, n, 1 / fps))
    S['sadem_walk'] = (ROOM + near('sadem_woman', -40) + "focus='sadem_woman';", anim_frames('sadem_woman', 'walk', 8, 1 / 8, 'n.walking=true;'))
    S['sadem_sleep_at_evan'] = (ROOM + "flags('l5_sadem_at_evan');run(2);" + near('sadem_evan', -24) + "focus='sadem_evan';"
                                "runEffects([{intrusion:{kind:'eye_glow',npc:'sadem_evan',alpha:.9,id:'rv'}}]);run(30);",
                                anim_frames('sadem_evan', 'sleep', 6, 1 / 3))
    S['evan_beside_sadem'] = (ROOM + near('sadem_woman', -26) + "focus='sadem_woman';", ["shot()"])
    return S


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--only', nargs='*')
    ap.add_argument('--scale', type=int, default=2)
    a = ap.parse_args()
    base.run(set(a.only or []), a.scale, shots(), OUT)
