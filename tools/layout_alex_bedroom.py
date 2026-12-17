# Alex bedroom layout in engine px (Alex = 66) -> content/levels/level4_sneaking_out/level4_sneaking_out.level.json
# Usage: python tools/layout_alex_bedroom.py content/levels/level4_sneaking_out/level4_sneaking_out.level.json
# The level JSON is the master the build reads; this script is the convenient way to re-tune the room geometry.
# Merges: replaces only the alex_bedroom room (the other rooms and the level header belong to tools/layout_level4.py).
# Geometry and dressing are the approved first pass (2026-11-28); the Level 4 scene pass added the night view,
# the hallway door, Darcy's interruption and the scene triggers below.
import json,sys
K=220/150
J=lambda e:round(e/K,2)             # engine px -> JSON px (x, sizes)
FY=lambda z:round(190+z/K,2)         # floor depth z (engine) -> JSON y
WY=lambda up:round(190-up/K,2)       # height above the floor line on the back wall -> JSON y
W,D,WALL=192,72,100                  # room width, floor depth, wall height (engine px)
def bg(sprite,x,up=0,**k):return {"sprite":sprite,"atlas":"interior_kit_atlas","pos":{"x":J(x),"y":WY(up)},**k}
def wall(id_,sprite,cx,up,**k):return {"id":id_,"sprite":sprite,"atlas":"interior_kit_atlas","layer":"wall","pos":{"x":J(cx),"y":WY(up)},"solid":False,**k}
def furn(id_,sprite,cx,zfront,fp=None,height=None,solid=True,**k):
    d={"id":id_,"sprite":sprite,"atlas":"interior_kit_atlas","pos":{"x":J(cx),"y":FY(zfront)},"solid":solid,**k}
    if fp: d["footprint"]={"x":J(fp[0]),"y":FY(fp[1]),"w":J(fp[2]-fp[0]),"h":J(fp[3]-fp[1])}
    if height is not None: d["height"]=J(height)
    return d
def ontop(id_,sprite,of,dx,inset=1,**k):return {"id":id_,"sprite":sprite,"atlas":"interior_kit_atlas","on_top":{"of":of,"x":J(dx),"inset":J(inset)},"pos":{"x":0,"y":190},"solid":False,**k}
def bark(t):return {"bark":{"speaker":"alex","text":t}}
def look(id_,x0,z0,x1,z1,text,**k):return {"id":id_,"on":"interact","once":False,"area":{"x":J(x0),"y":FY(z0),"w":J(x1-x0),"h":J(z1-z0)},"effects":[bark(text)],**k}
F=lambda f:{"flag":f}
NF=lambda f:{"not_flag":f}
ALL=lambda *c:{"all":list(c)}
def area(x0,z0,x1,z1):return {"x":J(x0),"y":FY(z0),"w":J(x1-x0),"h":J(z1-z0)}
def act(id_,x0,z0,x1,z1,cond,effects,**k):return {"id":id_,"on":"interact","once":False,"area":area(x0,z0,x1,z1),"if":cond,"effects":effects,**k}
def toggle(id_,x0,z0,x1,z1,flag,off_text,on_text):
    a={"x":J(x0),"y":FY(z0),"w":J(x1-x0),"h":J(z1-z0)}
    return [{"id":id_+"_a","on":"interact","once":False,"area":a,"if":{"not_flag":flag},"effects":[{"set_flag":flag},bark(off_text)]},
            {"id":id_+"_b","on":"interact","once":False,"area":a,"if":{"flag":flag},"effects":[{"clear_flag":flag},bark(on_text)]}]
room={"id":"alex_bedroom","name":"Alex's room","size":{"w":J(W),"h":360},
 "floor":{"top":190,"bottom":FY(D),"tile":"bedroom_floor_wood"},
 "camera":{"mode":"fixed","zoom":3,"bounds":{"x":0,"y":WY(WALL),"w":J(W),"h":round(FY(D)-WY(WALL)+2/K,2)},"outside_fill":"#0b0910",
   "notes":"Engine px: 192 wide, wall 100, floor depth 72 (Alex 66). 3x fits the whole room in the 320x181 visible span."},
 "lighting":{"ambient":"#3e4a5e","sources":[{"id":"desk_lamp","prop":"desk_lamp","at":{"x":J(-5),"h":J(16)},"radius":J(66),"color":"#ffd795","intensity":1.05,"falloff":"smooth","glow":0.3,
     "on_if":{"not_flag":"l4_bedroom_lamp_off"},"notes":"Sole light at scene start. 'at' is relative to the lamp's base on the workbench; h = lamp head."}],
   "notes":"Cool dim ambient, ceiling fixture off (not placed), blinds closed. First-pass values: tune against playtest."},
 "spawns":{"start":{"x":J(96),"y":FY(44)},"from_hall":{"x":J(163),"y":FY(22)}},
 "background":[
   bg("bedroom_wall_deco",0,repeat_x=False,notes="Deco panel frames the window/bed side of the wall"),
   bg("bedroom_wall_plain",132,repeat_x=True),
   {"exterior":"night","sprite":"haven_night_skyline","sprite_x":J(-120),"sprite_drop":J(18),"pos":{"x":J(35),"y":WY(30)},"size":{"w":J(28),"h":J(38)},"notes":"Night view behind the window opening (independent of wall art; skyline is a separate layer). Visible only when the window is open."},
   {"sprite":"bedroom_floor_wood","atlas":"interior_kit_atlas","floor":True},
   bg("poster_wolf",4,48), bg("poster_blueprint",84,52), bg("poster_fist",106,50), bg("photo_friends",72,62), bg("photo_sunset",72,51),
   bg("sticker_cassette",124,54), bg("bedroom_outlet",70,5), bg("bedroom_switch",128,40), bg("bedroom_vent",98,86),
   bg("shelf_wall",32,80), bg("books_stack",36,80+7), bg("snow_globe",48,80+7), bg("speaker_small",55,80+7)],
 "props":[
   wall("window","bedroom_blinds_closed",49,26,states=[{"if":{"flag":"l4_bedroom_window_open"},"sprite":"bedroom_window_open"}],notes="Blinds closed at start (no daylight); opens to the fire escape later."),
   wall("bedroom_door","bedroom_door_closed",163,0,states=[{"if":ALL(F("l4_darcy_at_door"),NF("l4_darcy_interrupt_complete")),"sprite":"bedroom_door_open"}],notes="Leads to the upstairs hallway. Open while Darcy stands in it (bedroom_door_open shares its canvas)."),
   furn("nightstand","nightstand_wood",15,20,fp=(6,2,25,18)),
   ontop("bodyspray","sword_bodyspray","nightstand",-4,**{"if":NF("l4_spray_in_hand")},notes="Hidden while Alex holds the can (the bodyspray frames draw it in his hand)."),ontop("energy_can","energy_can","nightstand",4),
   furn("workbench","desk_secondhand",104,20,fp=(76,1,132,19),height=30,notes="Desk top 30 px. Tabletop props sit on its sprite top."),
   ontop("component_drawers","component_drawers_small","workbench",-20),ontop("multimeter","multimeter","workbench",-11),
   ontop("screwdrivers","screwdriver_set","workbench",-3,inset=2),ontop("stereo","bayze_stereo_open","workbench",4,notes="Disassembled Bayze stereo (inspect only). After the diagnosis the capacitor is out: empty plate + loose capacitor (2026-12-04 props handoff).",states=[{"if":F("l4_stereo_inspected"),"sprite":"bayze_stereo_open_empty"}]),
   ontop("stereo_capacitor","variable_capacitor","workbench",11,inset=2,**{"if":F("l4_stereo_inspected")}),
   ontop("stereo_screws","bayze_stereo_screws","workbench",14,inset=2),ontop("desk_lamp","desk_lamp_off","workbench",21,notes="Body art is the neutral sprite; light from room lighting."),
   furn("salvage_box","salvage_box",118,24,solid=False,notes="Under the desk's knee space."),
   furn("chair","chair_hoodie",119,34,fp=(110,27,128,34),states=[{"if":{"flag":"l4_hoodie_taken"},"sprite":"chair_hoodie_plain"}],notes="Black hoodie on the chair; plain state shares the canvas."),
   furn("bed","bed_single_messy",45,66,fp=(6,38,84,66),height=20,notes="Messy bed (Batch 2 top left). Walkway behind it, z 20-38."),
   furn("clothes_pile","clothes_pile",100,66,solid=False),
   furn("board","skateboard_floor",160,62,solid=False,**{"if":NF("l4_board_collected")},notes="Alex's board, lying on the floor near the door. Collected after Evan's message (flag only: the board is innate, no item)."),
   furn("headphones","headphones",88,70,solid=False)],
 "npcs":[{"id":"darcy_interrupt","character":"darcy","name":"Darcy","pos":{"x":J(163),"y":FY(8)},"facing":"left","anim":"idle",
   "if":ALL(F("l4_darcy_at_door"),NF("l4_darcy_interrupt_complete")),"notes":"Darcy in the doorway during the interruption only; afterwards she is in her own room."}],
 "exits":[{"id":"to_hall","kind":"door","area":area(140,0,186,22),"to_room":"upstairs_hallway","to_spawn":"from_alex","locked_if":NF("l4_evan_message_read"),"locked_bark":"Not yet."}],
 "triggers":[
   look("look_stereo",86,20,124,46,"Three-dollar capacitor. Three-thousand-dollar stereo. Fuckin' rich people.",**{"if":F("l4_stereo_inspected")}),
   act("stereo_diagnose",86,20,124,46,NF("l4_stereo_inspected"),[{"script":[{"walk_to":{"x":J(121),"y":FY(39)}},{"face":"left"},{"pose":{"name":"stereo","once":True}},
       {"say":"l4_stereo_diagnosis"},{"objective":"Open the window. Grab the bodyspray."}]}],notes="Scene 01: diagnosis (no repair minigame). Alex sits cross-legged on the desk chair (2026-12-17 tank-top sheet E as alex_tank_top stereo0-5, lifted to the seat; no chair or prop baked into the art). His hands reach the desk front, not the stereo's controls: see design/levels/alex_tank_top_bedroom_handoff/INTEGRATION.md."),
   *toggle("lamp",128,20,150,42,"l4_bedroom_lamp_off","Little bastard flickers sometimes, but it works.","There we go."),
   look("look_bed",20,22,84,34,"Should probably wash those sheets."),
   look("look_clothes",88,52,112,70,"Clean enough."),
   look("look_bodyspray",4,18,28,32,"Sword. Accept no substitutes.",**{"if":{"any":[NF("l4_stereo_inspected"),F("l4_darcy_interrupt_complete")]}}),
   act("spray_window_first",4,18,28,32,ALL(F("l4_stereo_inspected"),NF("l4_bedroom_window_open"),NF("l4_darcy_interrupt_complete")),[bark("Window first. Air it out.")]),
   act("spray_interrupt",4,18,28,32,ALL(F("l4_stereo_inspected"),F("l4_bedroom_window_open"),NF("l4_darcy_interrupt_complete")),[{"script":[
       {"walk_to":{"x":J(32),"y":FY(26)}},{"face":"right"},{"set_flag":"l4_spray_in_hand"},{"pose":{"name":"bodyspray","once":True}},{"wait":.5},{"set_flag":"l4_darcy_at_door"},{"npc_anim":{"id":"darcy_interrupt","anim":"spray"}},{"wait":.7},
       {"say":"l4_darcy_interrupt"},{"wait":.8},{"bark":{"speaker":"narrator","text":"*Bzzt.* Alex's phone."}},{"say":"l4_evan_message"},
       {"objective":"Grab your hoodie and your board, then talk to Darcy."},{"clear_flag":"l4_spray_in_hand"}]}],notes="Darcy opens the door as Alex sprays (untimed; no punitive timer)."),
   act("take_hoodie",100,24,136,46,ALL(F("l4_evan_message_read"),NF("l4_hoodie_collected")),[{"script":[{"walk_to":{"x":J(126),"y":FY(42)}},{"face":"right"},{"set_flag":"l4_hoodie_taken"},{"pose":{"name":"dress","once":True}},{"wait":1.5},{"set_flag":"l4_hoodie_collected"},bark("Can't go out like this.")]}],
       notes="Tank-top Alex pulls on the charcoal hoodie (alex_tank_top dress0-5); the flag switches player.appearance to the hoodie atlas when the dressing ends."),
   look("look_posters",56,20,80,30,"Man, I gotta see them live someday."),
   look("look_board",146,50,176,70,"Later.",**{"if":NF("l4_evan_message_read")}),
   act("take_board",146,50,176,70,ALL(F("l4_evan_message_read"),NF("l4_board_collected")),[{"set_flag":"l4_board_collected"},bark("Let's get the fuck outta here.")]),
   act("window_a",32,10,66,26,NF("l4_bedroom_window_open"),[{"set_flag":"l4_bedroom_window_open"},bark("Air it out.")]),
   act("window_b",32,10,66,26,ALL(F("l4_bedroom_window_open"),NF("l4_stereo_inspected")),[{"clear_flag":"l4_bedroom_window_open"},bark("Better keep that shut.")]),
   act("window_gear",32,10,66,26,ALL(F("l4_bedroom_window_open"),F("l4_evan_message_read"),{"any":[NF("l4_hoodie_collected"),NF("l4_board_collected")]}),[bark("Hoodie. Board. Then I'm gone.")]),
   act("window_darcy",32,10,66,26,ALL(F("l4_bedroom_window_open"),F("l4_hoodie_collected"),F("l4_board_collected"),NF("l4_darcy_cover_discussed")),[bark("Darcy first. Somebody's gotta not see me.")]),
   act("window_escape",32,10,66,26,ALL(F("l4_bedroom_window_open"),F("l4_hoodie_collected"),F("l4_board_collected"),F("l4_darcy_cover_discussed"),NF("l4_bedroom_escaped")),[{"script":[
       {"bark":{"speaker":"alex","text":"Alright. Easy."}},{"walk_to":{"x":J(49),"y":FY(14)}},{"face":"left"},{"pose":{"name":"window","once":True}},{"wait":1.0},{"set_flag":"l4_bedroom_escaped"},
       {"go":{"room":"fire_escape","spawn":"window","h":J(80)}},{"objective":"Climb down (E at the ladder)."}]}],notes="Window exit: scripted transition to the fire escape landing.")],
 "style":{"d":"kit","grid":[0,0]},
 "notes":"Approved first pass (design/levels/level4_bedroom/) + Level 4 scene pass (design/levels/level4_handoff/): night view, hallway door, diagnosis, Darcy's interruption, Evan's message, hoodie/board, window escape. No electronics repair, no skateboard scoring."}
L=json.load(open(sys.argv[1]))
L["rooms"]=[room if r["id"]=="alex_bedroom" else r for r in L["rooms"]]
if not any(r["id"]=="alex_bedroom" for r in L["rooms"]):L["rooms"].insert(0,room)
import os as _os;sys.path.insert(0,_os.path.dirname(_os.path.abspath(__file__)))
from generated_guard import Guard  # ownership: never overwrite hand edits (tools/generated_guard.py)
G=Guard(__file__);G.write(sys.argv[1],L,indent=1,owns=lambda k:k=="room:alex_bedroom");G.finish()
