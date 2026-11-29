# Alex bedroom layout in engine px (Alex = 66) -> content/levels/level4_sneaking_out/level4_sneaking_out.level.json
# Usage: python tools/layout_alex_bedroom.py content/levels/level4_sneaking_out/level4_sneaking_out.level.json
# The level JSON is the master the build reads; this script is the convenient way to re-tune the room geometry.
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
 "spawns":{"start":{"x":J(96),"y":FY(44)}},
 "background":[
   bg("bedroom_wall_deco",0,repeat_x=False,notes="Deco panel frames the window/bed side of the wall"),
   bg("bedroom_wall_plain",132,repeat_x=True),
   {"exterior":"dusk","pos":{"x":J(35),"y":WY(30)},"size":{"w":J(28),"h":J(38)},"notes":"View behind the window opening (independent of wall art). Visible only when the window is open."},
   {"sprite":"bedroom_floor_wood","atlas":"interior_kit_atlas","floor":True},
   bg("poster_wolf",4,48), bg("poster_blueprint",84,52), bg("poster_fist",106,50), bg("photo_friends",72,62), bg("photo_sunset",72,51),
   bg("sticker_cassette",124,54), bg("bedroom_outlet",70,5), bg("bedroom_switch",128,40), bg("bedroom_vent",98,86),
   bg("shelf_wall",32,80), bg("books_stack",36,80+7), bg("snow_globe",48,80+7), bg("speaker_small",55,80+7)],
 "props":[
   wall("window","bedroom_blinds_closed",49,26,states=[{"if":{"flag":"l4_bedroom_window_open"},"sprite":"bedroom_window_open"}],notes="Blinds closed at start (no daylight); opens to the fire escape later."),
   wall("bedroom_door","bedroom_door_closed",163,0,notes="Leads to the upstairs hallway (next pass). bedroom_door_open shares its canvas."),
   furn("nightstand","nightstand_wood",15,20,fp=(6,2,25,18)),
   ontop("bodyspray","sword_bodyspray","nightstand",-4),ontop("energy_can","energy_can","nightstand",4),
   furn("workbench","desk_secondhand",104,20,fp=(76,1,132,19),height=30,notes="Desk top 30 px. Tabletop props sit on its sprite top."),
   ontop("component_drawers","component_drawers_small","workbench",-20),ontop("multimeter","multimeter","workbench",-11),
   ontop("screwdrivers","screwdriver_set","workbench",-3,inset=2),ontop("stereo","bayze_stereo_open","workbench",4,notes="Disassembled Bayze stereo (inspect only)."),
   ontop("stereo_screws","bayze_stereo_screws","workbench",14,inset=2),ontop("desk_lamp","desk_lamp_off","workbench",21,notes="Body art is the neutral sprite; light from room lighting."),
   furn("salvage_box","salvage_box",118,24,solid=False,notes="Under the desk's knee space."),
   furn("chair","chair_hoodie",119,34,fp=(110,27,128,34),states=[{"if":{"flag":"l4_hoodie_collected"},"sprite":"chair_hoodie_plain"}],notes="Black hoodie on the chair; plain state shares the canvas."),
   furn("bed","bed_single_messy",45,66,fp=(6,38,84,66),height=20,notes="Messy bed (Batch 2 top left). Walkway behind it, z 20-38."),
   furn("clothes_pile","clothes_pile",100,66,solid=False),
   furn("board","skateboard_floor",160,62,solid=False,notes="Alex's board, lying on the floor near the door. Not collected in this pass."),
   furn("headphones","headphones",88,70,solid=False)],
 "exits":[],
 "triggers":[
   look("look_stereo",86,20,124,46,"Three-dollar capacitor. Three-thousand-dollar stereo. Fuckin' rich people."),
   *toggle("lamp",128,20,150,42,"l4_bedroom_lamp_off","Little bastard flickers sometimes, but it works.","There we go."),
   look("look_bed",20,22,84,34,"Should probably wash those sheets."),
   look("look_clothes",88,52,112,70,"Clean enough."),
   look("look_bodyspray",4,18,28,32,"Sword. Accept no substitutes."),
   look("look_posters",56,20,80,30,"Man, I gotta see them live someday."),
   look("look_board",146,50,176,70,"Let's get the fuck outta here."),
   *toggle("window",32,10,66,26,"l4_bedroom_window_open","Air it out.","Better keep that shut."),
   look("door",140,8,186,22,"Not yet.")],
 "notes":"First pass (design/levels/level4_bedroom/): room construction and dressing only. No scene sequence, Darcy, phone or escape yet; no electronics repair, no skateboard scoring."}
L={"format":"shadows2d.level/1","id":"level4_sneaking_out","title":"Level 4: Sneaking Out","order":"4","status":"draft",
 "summary":"Alex's bedroom, Conant residence, afternoon. First pass: the room built from the bedroom handoff art with the Alpha camera and lighting. Scene sequence comes next.",
 "goal":"Look around your room.",
 "player":{"party":["alex"],"start_room":"alex_bedroom","start_spawn":"start","disabled":["attack","powers","board","dash"]},
 "rooms":[room],
 "notes":"Design: design/levels/level4_sneaking_out.md and design/levels/level4_bedroom/. Art: art/requests/alex_bedroom_extraction.json -> art/atlases/prototype/interior_kit_atlas.png."}
open(sys.argv[1],'w').write(json.dumps(L,indent=1,ensure_ascii=False)+"\n")
