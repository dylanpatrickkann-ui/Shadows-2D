"""Scenarios of the end-to-end campaign regression (campaign.py). Expected states come from the approved campaign map
(design/gdd/campaign_map.md), the power schedule (design/gdd/README.md section 6) and the level masters."""
import json

from game import PLAY_ORDER, new_game, play_on

# level -> who the player controls at its start, their group, and what is refused there
LEADS = {"opening": ("alex", "main"), "haven_morning": ("evan", "main"), "prologue_party": ("alex", "main"), "level1_errand": ("evan", "main"),
         "level3_arkham_park": ("evan", "main"), "level4_sneaking_out": ("alex", "main"), "level5_the_study": ("evan", "main"),
         "interlude_01_blue_rose": ("rose", "rose"), "level6_infiltration": ("rose", "rose"), "hospital_awakening": ("evan", "main"),
         "maintenance_room": ("evan", "main"), "emera_drone_bay": ("emera", "emera"), "emera_lift_restaurant": ("emera", "emera"),
         "skyway_bar": ("alex", "main"), "fangs_point": ("evan", "main")}
FP_LEADS = [("fp_skyport", "evan"), ("fp_checkpoint", "evan"), ("fp_service_corridor", "sophetia"), ("fp_lower_dock", "emera"), ("fp_observation", "alex"), ("fp_open_sea", "emera")]
# what the story must have recorded when Act I ends, whatever was skipped, lost or interrupted
STORY = ["prologue_rooftop_evan_completed", "l1_crossing_clear", "l1_met_chuck", "diner_breakfast_completed", "l3_tim_spoken", "l3_flyer_read", "l3_departed", "l4_darcy_cover_discussed", "l4_hoodie_collected",
         "l4_guilt_scene_complete", "l5_waiver_signed", "l5_study_done", "int_blue_rose_done", "l6_restored", "l6_stairs", "he_alex_up", "he_rose_met", "he_escaped", "awakening_evan", "awakening_alex",
         "l_maint_voicemail_left", "mr_clothes_given", "bay_lift", "el_message_heard", "sophetia_met", "fp_guardian_down", "fp_split", "power_telepathy_send_alex", "fp_landed", "fp_door_open", "fp_wrench_thrown",
         "fp_boarded", "fp_xeras_dock", "fp_window", "fp_alex_restrained", "fp_fallen", "act1_complete"]
EARLY = ["power_telepathy_evan", "power_precognition_evan", "power_devour_alex", "power_chronokinesis_alex", "power_sketch_evan"]


def finished(c, r, tag=""):
    c.ok("Act I is finished and its card is shown" + tag, r["how"] == "end" and r["at"]["level"] == "fangs_point" and r["at"].get("card") == "End of Act I", r)
    fl = set(r["at"]["flags"])
    c.ok("every story outcome of the act is recorded" + tag, not set(STORY) - fl, sorted(set(STORY) - fl))
    c.ok("no Act II power has opened early" + tag, not set(EARLY) & fl, sorted(set(EARLY) & fl))


def lead_checks(c, lv, rooms, leads=FP_LEADS):
    bad = [(q["level"], q["hero"], q["party"], q["roster"]) for q in lv if (q["hero"], q["roster"]) != LEADS[q["level"]] or q["party"] != [q["hero"]]]
    c.ok("each level starts with its own lead, alone in the party, with their own group", not bad, bad)
    want = [f"fangs_point/{r}:{h}" for r, h in leads]
    it = iter(rooms)
    c.ok("Fang's Point passes from Evan to Sophetia, Emera and Alex in the approved rooms", all(w in it for w in want), [r for r in rooms if r.startswith("fangs_point")])


def full(g, c):
    """New Game to the end of Act I, reading every scene; state carried between levels"""
    new_game(g)
    r = play_on(g, vials=True)
    lv, rooms = g.log("levels"), g.log("rooms")
    c.ok("every campaign level is played once, in order, without the menu", [q["level"] for q in lv] == PLAY_ORDER, [q["level"] for q in lv])
    finished(c, r)
    lead_checks(c, lv, rooms)
    at = {q["level"]: q for q in lv}
    c.ok("everyone starts with full, own HP (nobody inherits another character's)", all(q["hp"] == q["maxHp"] for q in lv), [(q["level"], q["hero"], q["hp"], q["maxHp"]) for q in lv])
    c.ok("the party's drunkenness ends with the party", [q["level"] for q in lv if q["drunk"]] == ["prologue_party"], [q["level"] for q in lv if q["drunk"]])
    c.ok("powers: none before the maintenance room, Shadow Strike (and Alex's Claw) after it",
         all(not q["story"] for q in lv if PLAY_ORDER.index(q["level"]) <= PLAY_ORDER.index("maintenance_room")) and at["skyway_bar"]["story"] == ["shadow_strike", "shadow_claw"] and at["fangs_point"]["story"] == ["shadow_strike"],
         {q["level"]: q["story"] for q in lv})
    main = [q for q in lv if q["roster"] == "main" and PLAY_ORDER.index(q["level"]) >= PLAY_ORDER.index("level4_sneaking_out")]
    c.ok("the ichor bought from the dealer stays in the boys' pockets while Rose and Emera lead", all("ichor_vial" in q["inv"] for q in main) and not any(q["inv"] for q in lv if q["roster"] != "main"), [(q["level"], q["inv"]) for q in lv])
    c.ok("marks carry over and are never lost at a change of lead", len({q["marks"] for q in main}) == 1, [(q["level"], q["marks"]) for q in main])
    pockets = g.ev("JSON.parse(JSON.stringify(S.rosters))")
    c.ok("Rose keeps what she took in the hospital in her own pockets", {i["id"]: i.get("qty", 1) for i in pockets["rose"]["inv"]} == {"staff_pass": 1, "ichor_vial": 2}, pockets.get("rose"))
    mem = g.log("mem")
    diag = g.log("diag")
    c.ok("no missing pose, prop, camera or transition anywhere", not diag, diag[:6])
    sav = g.page.evaluate("JSON.parse(localStorage.getItem('s2d_save_book_one'))")
    c.ok("the finished act is in the save, which goes on in Act II", sav["flags"].get("act1_complete") == 1 and sav["level"] == "act2_blue_rose_fall", [sav["level"]])
    g.click("#end-next")
    at = g.ev("({level:levelIdOf(LEVEL),hero:HERO,party:[...S.party],inv:S.inv.map(i=>i.id),marks:S.marks,running})")
    c.ok("the act's card continues into Act II with Evan, his pockets and his marks", at["running"] and at["level"] == "act2_blue_rose_fall" and at["hero"] == "evan" and "ichor_vial" in at["inv"] and at["marks"] == main[-1]["marks"], at)
    g.open()
    g.click("#cont")
    c.ok("... and so does Continue after closing the page", g.ev("running&&levelIdOf(LEVEL)") == "act2_blue_rose_fall")
    return {"result": r, "levels": lv, "rooms": rooms, "decoded_mb": mem}


def skip(g, c):
    """New Game to the end of Act I, holding Esc through every cinematic"""
    new_game(g)
    r = play_on(g, skip=True)
    lv, rooms = g.log("levels"), g.log("rooms")
    want = PLAY_ORDER
    c.ok("skipping never drops a level", [q["level"] for q in lv] == want, [q["level"] for q in lv])
    finished(c, r)
    lead_checks(c, lv, rooms, FP_LEADS[:-1])   # the skipped finale never shows the sea
    sk = g.log("skipped")
    c.ok("cinematics were really skipped", len(sk) > 25, sk)
    c.ok("no diagnostics while skipping", not g.log("diag"), g.log("diag")[:6])
    return {"result": r, "levels": lv, "skipped": sk, "sim_s": r["sim_s"]}


CMP = """(()=>{const s=JSON.parse(localStorage.getItem(SAVE_KEY)),d=[],q=(k,a,b)=>{if(JSON.stringify(a)!==JSON.stringify(b))d.push([k,a,b])};
q('level',s.level,levelIdOf(LEVEL));q('hero',s.hero,HERO);q('party',s.party,S.party);q('room',s.cp.room,rk);q('x',Math.round(s.cp.x),Math.round(p.x));q('marks',s.marks,S.marks);
q('inv',s.inv.map(i=>[i.id,i.qty||1]),S.inv.map(i=>[i.id,i.qty||1]));q('flags',Object.keys(s.flags).sort(),Object.keys(S.flags).sort());q('rosters',s.rosters||{},S.rosters);
q('roster',s.roster||LEVELS[LEVEL].roster||'main',S.roster);q('goal',s.goal||null,S.goal||null);q('hp',Math.round(s.chars[s.hero].hp),Math.round(p.hp));q('story',s.chars[s.hero].story,CH().story);
q('running',true,running);q('sheet',true,!!heroSpriteKey());return d})()"""


def resume(g, c):
    """Close the page at every checkpoint and Continue; then play on from there"""
    new_game(g)
    seen, bad, n, last = [], [], 0, None
    while True:
        r = g.play(stopOnSave=True, vials=True, lastSave=last)
        if r["how"] == "end" and r["at"].get("next") and r["at"]["level"] != PLAY_ORDER[-1]:   # closing the page on the completion card is a resume point too
            r["how"] = "saved"
        if r["how"] != "saved":
            break
        n += 1
        last = g.log("saveSig") or last
        g.trace(f"{n} saved at {r['at']['level']}/{r['at']['room']} {r['at']['hero']} {r['sim_s']} s")
        g.open()
        g.click("#cont")
        d = g.ev(CMP) if g.ev("!!JSON.parse(localStorage.getItem(SAVE_KEY)).cp") else []
        q = g.ev("BOT.snap()")
        seen.append(f"{q['level']}/{q['room']}:{q['hero']}")
        if d:
            bad.append([seen[-1], d])
        if n > 200:
            break
    c.ok("a saved game comes back exactly as it was saved (place, lead, party, pockets, flags, goal, HP, powers)", not bad, bad[:4])
    c.ok("every campaign level offers at least one resume point", {s.split('/')[0] for s in seen} >= set(PLAY_ORDER) - {"opening"}, sorted(set(PLAY_ORDER) - {s.split('/')[0] for s in seen}))
    want = {"fangs_point/fp_checkpoint:evan", "fangs_point/fp_service_corridor:sophetia", "fangs_point/fp_lower_dock:emera", "fangs_point/fp_observation:alex"}
    c.ok("Fang's Point resumes in the right perspective at every stage", want <= set(seen), sorted(want - set(seen)))
    finished(c, r, f" after {n} interruptions")
    return {"result": r, "resumed_at": seen}


def interrupt(g, c):
    """Close the page at arbitrary moments (mid-scene, mid-fight, mid-conversation) and Continue"""
    new_game(g)
    n, trail, step = 0, [], 0
    waits = [31, 47, 12, 73, 19, 58, 26, 90]
    while n < 60:
        r = g.play(quitAt=waits[n % len(waits)] + 45 * step)
        if r["how"] == "end" and r["at"].get("next") and r["at"]["level"] != PLAY_ORDER[-1]:
            g.click("#end-next")
            continue
        if r["how"] != "quit":
            break
        n += 1
        before = (r["at"]["level"], r["at"]["room"])
        g.open()
        if not g.page.is_visible("#cont"):   # nothing saved yet: the player starts again
            g.click("#playO")
            step += 1
            trail.append([before, "new game"])
            continue
        g.click("#cont")
        q = g.ev("BOT.snap()")
        trail.append([before, (q["level"], q["room"])])
        step = step + 1 if len(trail) > 1 and trail[-1][1] == trail[-2][1] else 0   # no new checkpoint reached: play a little longer next time
    c.ok("the campaign survives being closed at arbitrary moments", n >= 15, n)
    finished(c, r, f" after {n} interruptions")
    lost = [t for t in trail if t[1] != "new game" and t[0][0] != t[1][0] and not (t[0][0] == "opening" or t[1][0] == "opening")]
    c.ok("an interruption never costs a whole level", not lost, lost)
    return {"result": r, "trail": trail}


def retry(g, c):
    """Lose every fight once, then win it"""
    new_game(g)
    r = play_on(g, die=True, skip=True, yard=True)
    died = g.log("died")
    c.ok("all four Act I fights can be lost", {k for k, v in died.items() if v["ko"]} == {"hm_street_fight", "first_drone", "yard_drones", "fp_guardian"}, {k: [v["ko"], v["s"]] for k, v in died.items()})
    c.ok("after a knock-out: full HP, control back, the fight is over", all(v["after"]["hp"] == v["after"]["maxHp"] and not v["enc"] for v in died.values()), {k: [v["after"]["hp"], v["after"]["maxHp"], v["enc"]] for k, v in died.items()})
    keep = ("level", "room", "hero", "party", "inv", "marks", "story", "dis")
    lost = {k: [(q, v["before"][q], v["after"][q]) for q in keep if v["before"][q] != v["after"][q]] + sorted(set(v["before"]["flags"]) - set(v["after"]["flags"])) for k, v in died.items()}
    c.ok("a knock-out costs no items, marks, powers or story, and the player stays in that room", not any(lost.values()), lost)
    finished(c, r, " after losing every fight")
    return {"result": r, "died": died, "ko": g.log("ko")}


def caught(g, c):
    """Level 6: be seen by the guard, return to the last safe checkpoint, then get through"""
    g.open()
    g.page.evaluate("localStorage.clear()")
    g.click("#open-tests")
    g.click("#play6")
    r = g.play(stop="rk==='records_corridor'")
    c.ok("Rose reaches the guarded corridor", r["how"] == "stop", r)
    q = g.ev("""(async()=>{const n=S.seen,f=Object.keys(S.safeStealth.flags).sort().join(),cp=S.safeStealth.cp.room;let k=0;
      while(rk==='records_corridor'&&!/^Spotted/.test(toast.s)&&k++<30*90){const G=room.npcs.find(q=>q.id===room.observer.npc),dx=G.x+G.face*60-p.x,dz=G.z-p.z;
        BOT.key('left',dx<-8);BOT.key('right',dx>8);BOT.key('up',dz<-6);BOT.key('down',dz>6);await BOT.tick()}
      BOT.freeKeys();const s=toast.s;await BOT.run(.5);return {s,same:Object.keys(S.flags).sort().join()===f,room:rk===cp,running,hero:HERO,inv:S.inv.map(i=>i.id)}})()""")
    c.ok("being seen returns her to the last safe checkpoint with her progress", q["s"].startswith("Spotted") and q["same"] and q["room"] and q["running"] and q["inv"] == ["staff_pass"], q)
    r = g.play(stop="LEVEL==='awakening'")
    c.ok("she can still finish the level", r["how"] == "stop" and r["at"]["hero"] == "evan", r)
    return {"result": r}


FOLLOW = "npcsHere().filter(n=>n.follow).map(n=>({id:n.id,x:n.x/K,z:FY0+n.z/K,gap:n.follow.gap,d:Math.hypot(n.x-p.x,n.z-p.z)/K,face:n.face,on:!!n.walking,hold:n.follow.hold||null}))"


def companions(g, c):
    """Followers at Fang's Point: the party on the concourse, Evan behind Sophetia, Rose beside Alex"""
    g.open()
    g.page.evaluate("localStorage.clear()")
    g.click("#open-tests")
    g.click("#playFP_walk")
    walk = lambda k, s: g.ev(f"(async()=>{{BOT.key('{k}',true);let far=0,cross=0;const out=[];for(let i=0;i<{s}*30;i++){{await BOT.tick();for(const n of npcsHere())if(n.follow)far=Math.max(far,Math.hypot(n.x-p.x,n.z-p.z)/K)}}BOT.key('{k}',false);await BOT.run(1.2);return {{far,list:{FOLLOW},x:p.x/K,face:p.face}}}})()")
    q = walk("right", 2)
    c.ok("Alex, Sophetia and Rose walk the concourse with Evan and catch up when he stops", sorted(n["id"] for n in q["list"]) == ["fp_alex_walk", "fp_rose_walk", "fp_sophetia_walk"] and q["far"] < 150 and all(n["d"] < n["gap"] + 16 and n["face"] == 1 and not n["on"] for n in q["list"]), q)
    e = g.ev("(async()=>{await BOT.tap('use');await BOT.run(.3);return {dlg:dlg.length,talk:!!S.talkNpc}})()")
    c.ok("a companion never takes the E key", e == {"dlg": 0, "talk": False}, e)
    r = g.play(stop="rk==='fp_checkpoint'&&S.enc&&!S.cine&&!dlg.length")
    g.ev("(async()=>{await BOT.run(4);return 1})()")
    q = g.ev(FOLLOW)
    c.ok("legacy Studio preview holds companions clear during the Guardian fight", r["how"] == "stop" and len(q) == 3 and all(abs(n["x"] - n["hold"]["x"]) < 4 and not n["on"] for n in q), [r["how"], q])
    g.play(stop="rk==='fp_service_corridor'&&!S.cine&&!S.run")
    q = walk("right", 1.5)
    c.ok("Sophetia leads Evan along on a short leash", [n["id"] for n in q["list"]] == ["fp_evan_descent"] and q["far"] < 75 and q["list"][0]["x"] < q["x"] and q["list"][0]["d"] < 40, q)
    x0 = q["list"][0]["x"]
    q = walk("left", .25)
    c.ok("when she turns back he waits instead of pushing past her", abs(q["list"][0]["x"] - x0) < 30 and q["list"][0]["d"] < 40, [x0, q])
    g.open()
    g.click("#cont")
    q = g.ev("({hero:HERO,room:rk,f:" + FOLLOW + "})")
    c.ok("after a reload he is beside her again", q["hero"] == "sophetia" and q["room"] == "fp_service_corridor" and len(q["f"]) == 1 and q["f"][0]["d"] < 40, q)
    r = g.play(stop="S.flags.fp_door_open")
    c.ok("the door answers to E although Evan stands next to her", r["how"] == "stop", r)
    g.play(stop="rk==='fp_observation'&&!S.cine&&!S.run")
    q = walk("right", 1)
    c.ok("Rose runs beside Alex to the window", [n["id"] for n in q["list"]] == ["fp_rose_run"] and q["far"] < 90, q)
    r = g.play(stop="S.cine&&S.cine.id==='cine_fp_window'")
    q = g.ev("(async()=>{for(let i=0;i<900&&!(S.cine&&S.cine.id==='cine_fp_window');i++)await BOT.tick();return npcsHere().filter(n=>/rose/.test(n.id)).map(n=>n.id)})()")
    c.ok("one Rose at the window: the follower gives way to the scene's own", q in (["fp_rose_window"], []), q)
    return {}


def controls(g, c):
    """Held keys, lost focus, the pause menu and character switching"""
    new_game(g)
    g.play(stop="S.cine&&S.cine.id==='cine_hm_wake'", skip=True)
    q = g.ev("""(async()=>{for(let i=0;i<600&&!(LEVEL==='morning'&&S.cine);i++)await BOT.tick();BOT.key('inv',true);for(let i=0;i<30*4;i++)await BOT.tick();const open=S.invOpen,cine=!!S.cine,room=rk;BOT.key('inv',false);return {open:!!open,cine,room}})()""")
    c.ok("holding Esc past the end of a skipped scene does not open the pause menu", q == {"open": False, "cine": False, "room": "evan_bedroom"}, q)
    q = g.ev("""(async()=>{await BOT.settle();await BOT.tap('inv');await BOT.run(.3);const a=!!S.invOpen;await BOT.tap('inv');await BOT.run(.3);return [a,!!S.invOpen]})()""")
    c.ok("Esc still opens and closes the menu", q == [True, False], q)
    q = g.ev("""(async()=>{window.dispatchEvent(new KeyboardEvent('keydown',{code:'ArrowRight'}));for(let i=0;i<6;i++)await BOT.tick();const x0=p.x;window.dispatchEvent(new Event('blur'));for(let i=0;i<20;i++)await BOT.tick();const x1=p.x;for(let i=0;i<20;i++)await BOT.tick();return {ran:x1-x0<60,stopped:Math.abs(p.x-x1)<1}})()""")
    c.ok("losing the window's focus lets go of every key", q == {"ran": True, "stopped": True}, q)
    q = g.ev("(async()=>{const h=HERO;await BOT.tap('switch');await BOT.run(.2);return [h,HERO,S.party.length]})()")
    c.ok("a story lead cannot be switched away", q == ["evan", "evan", 1], q)
    return {}


def old_saves(g, c):
    """Saves made before Fang's Point joined the campaign"""
    g.open()
    old = {"save_version": 1, "campaign": "book_one", "level": "test_fangs_point", "hero": "sophetia", "party": ["sophetia"], "chars": {}, "marks": 3, "earned": 0, "inv": [], "seen": {},
           "flags": {"test_fp_guardian_down": 1, "test_fp_split": 1, "test_fp_landed": 1}, "cp": {"room": "fp_service_corridor", "x": 148.1, "z": 39.6}, "goal": "Reach the service door."}
    g.page.evaluate("s=>localStorage.setItem('s2d_save_book_one',JSON.stringify(s))", old)
    g.open()
    g.click("#cont")
    q = g.ev("BOT.snap()")
    c.ok("a save from the draft level continues in the campaign level", q["level"] == "fangs_point" and q["room"] == "fp_service_corridor" and q["hero"] == "sophetia" and q["party"] == ["sophetia"]
         and q["flags"] == ["fp_guardian_down", "fp_landed", "fp_split"], q)
    r = play_on(g, skip=True)
    c.ok("... and can be finished", r["how"] == "end" and "act1_complete" in r["at"]["flags"], r)
    return {"result": r}


def finale(g, c):
    """Fang's Point alone, from the test menu to the End of Act I card (a good one for --realtime)"""
    g.open()
    g.page.evaluate("localStorage.clear()")
    g.click("#open-tests")
    g.click("#playFP_walk")
    r = play_on(g)
    c.ok("the level plays from the concourse to the act's card", r["how"] == "end" and r["at"]["level"] == "fangs_point" and r["at"].get("card") == "End of Act I", r)
    lead_checks(c, [], g.log("rooms"))
    order = [x for x in g.log("cines")]
    want = ["cine_fp_guardian_intro", "cine_fp_split", "cine_fp_floor_cut", "cine_fp_fall", "cine_fp_doorknob", "cine_fp_wrench_throw", "cine_fp_hostage", "cine_fp_xeras_dock", "cine_fp_window", "cine_fp_below", "cine_fp_strike",
            "cine_fp_airship", "cine_fp_plummet", "cine_fp_falling", "cine_fp_splashdown"]
    c.ok("its fifteen cinematics play once each, in the approved order", order == want, order)
    c.ok("no missing pose, prop, camera or transition", not g.log("diag"), g.log("diag")[:6])
    c.ok("Xeras is his approved self here also without the study before it", g.ev("!!META.xeras_illustrated&&META.xeras===META.xeras_illustrated"))
    return {"result": r, "cines": order, "decoded_mb": g.log("mem")}


SCENARIOS = {"full": full, "skip": skip, "resume": resume, "interrupt": interrupt, "retry": retry, "caught": caught, "companions": companions, "controls": controls, "old_saves": old_saves, "finale": finale}
