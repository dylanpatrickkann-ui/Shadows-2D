extends RefCounted
## Typed state of everything that lives in a room. Positions are the engine's own logical pixels:
## x = across, z = floor depth, y = height above the floor. Screen y = FT + z - y (World.sy).
## Scalars only: Vector2 is 32-bit in Godot and would drift from the reference engine's 64-bit numbers.


class Hero:
	var x := 0.0
	var z := 0.0
	var y := 0.0
	var vx := 0.0
	var vz := 0.0
	var vy := 0.0
	var on := true
	var face := 1
	var anim := 0.0
	var land := 0.0
	var hp := 1.0
	var atk = null          ## {n, t, hit, queued, ph, a2}
	var dash = null         ## {t, vx, vz, inv}
	var dash_cd := 0.0
	var inv := 0.0
	var hurt_t := 0.0
	var kbx := 0.0
	var kbz := 0.0
	var board := false
	var cast = null         ## a running Art {aid, a, t, ph, hit, done, wind, act, rec, bonus}
	var channel = null
	var lunge = null
	var parry = null
	var tp = null           ## Shadow Step in transit {t, inv, x, z, buff}
	var shield = null
	var reflect = null
	var buffs := {}
	var lurch = null        ## drunk stumble {t, vx, vz}
	var pose = null         ## {n, t, once, live, hold}
	var kin := false
	var hidden := false
	var hide_below = null   ## {z, h}
	var spawn := {"x": 0.0, "z": 0.0, "y": 0.0}
	var ctl = null          ## CharFX.Controller of semantic actions
	var act = null          ## the action being played (wardrobe.gd)
	var pair_hidden := false


class Block:
	var kind := ""
	var x := 0.0
	var z := 0.0
	var w := 0.0
	var d := 0.0
	var h := 0.0
	var blocks_drone := false
	var pass_player := false        ## an Art's construct: stops enemies and their shots, never the hero
	var cond = null
	var art = null
	var prop: Prop = null


class Prop:
	var data := {}          ## the authored prop
	var id = null
	var label := ""
	var cx := 0.0
	var zf := 0.0
	var elev := 0.0
	var wy := 0.0
	var sort_off := 0.0
	var scale := 1.0
	var flip_x := false
	var unlit := false
	var env = null          ## kit frame id
	var m := {}             ## legacy prop-board entry (content/props.json)
	var sw := 0.0
	var sh := 0.0
	var wall := false
	var layer = null
	var states = null
	var top = null          ## {of, dx, inset}
	var composite = null
	var anims = null
	var anim_name = null
	var anim_t := 0.0
	var blend = null
	var haze = null
	var cond = null
	var hid := false
	var rot := 0.0
	var alpha := 1.0
	var mv = null
	var brk := 0            ## blows a breakable has taken
	var ambient = null      ## ambient_motion + {x0, e0}
	var pivot_top := false
	var jxp := 0.0
	var jyp := 0.0


class Npc:
	var data := {}          ## the authored NPC
	var id := ""
	var x := 0.0
	var z := 0.0
	var y := 0.0
	var name := ""
	var face := -1
	var talks := 0
	var code := "x7"
	var sheet = null
	var anim := "idle"
	var anim_t := 0.0
	var anim_states = null
	var walk_anim = null
	var idle_sheet = null
	var idle_anim = null
	var barks = null
	var lines := []
	var barked := false
	var bub = null          ## {s, t}
	var tree = null
	var cinematic = null
	var sit := false
	var booth_prop = null
	var seated_pose = null
	var resting := false
	var cond = null
	var home := 0.0
	var smoke := false
	var wr = null           ## wander reach (px); null = stays put
	var dir := 1
	var w_t := 1.0
	var walking := false
	var running := false
	var follow = null
	var follow_on := false
	var scale := 1.0
	var sort_off := 0.0
	var clip_below = null
	var cine_hid := false
	var actor = null
	var mode_ := ""
	var mode_t := 0.0
	var flash := 0.0
	var follower := false   ## stands where their follower record says (company.gd)
	var restrained := false
	var ctl = null          ## as the hero's
	var act = null
	var pair_hidden := false


class Enemy:
	var id = null
	var k := ""
	var x := 0.0
	var z := 0.0
	var y := 44.0
	var x0 := 30.0
	var x1 := 0.0
	var sx := 0.0
	var sz := 0.0
	var hp := 1.0
	var max_hp := 1.0
	var state := "idle"
	var t := 0.0
	var face := -1
	var flash := 0.0
	var kb := 0.0
	var dead := false
	var dead_t := 0.0
	var hit_done := false
	var cvx := 0.0
	var cvz := 0.0
	var tw := 0.0
	var yielded := false
	var spared := false     ## down, not dead (combat.gd spares)
	var mortal := false     ## its fight ends in deaths: the encounter says "to_the_death"
	var gone := false
	var kill_credited := false
	var death_fired := false
	var enc_death := false
	# data-driven AI (content/ai, content/enemies)
	var ai = null
	var spawn_cfg := {}
	var look = null
	var act = null
	var v := {}
	var cds := {}
	var rcd := {}
	var once := {}
	var phase := -1
	var aggro := false
	var aggro_t := 0.0
	var st = null
	var st_t := 0.0
	var ph = null
	var atk_id = null
	var fired := {}
	var mv = null
	var invuln := 0.0
	var stagger_imm := 0.0
	var root = null         ## Arts: {t, T}
	var pull = null
	var vuln = null
	var deferred = null     ## reactions waiting for time to resume
	var speed := 0.0
	var hits := 0
	var last_hurt := -9.0
	var say = null
	var fly := false
	var ty := 36.0
	var home := {"x": 0.0, "z": 0.0}
	var seed_ := 0.0
	var boss = null
	var dying := false
	# statuses, support and allegiance (ailments.gd, allegiance.gd, ai_more.gd)
	var status := {}
	var ctl_imm := 0.0
	var absorb = null       ## a barrier {hp, max, t}
	var rally = null        ## {t, speed, rate}
	var expose := 0.0
	var buffs := []
	var disp = null         ## how it takes the hero; null = no disposition rules, always hostile
	var disp_force = null
	var provoked_by := ""
	var tgt = null          ## someone other than the hero it goes for {type, o}
	var tgt_t := 0.0
	var guard_on := false
	var guard_hits := 0
	var guard_last := -99.0
	var hidden := false
	var emerge = null       ## {x, z, t, T, col}
	var fled := false
	var orb = null
	var illusion := false
	var illusion_of = null
	var ill_t := 0.0
	# presentation
	var lx = null
	var lz = null
	var walked := 0.0
	var moving_t := 0.0


class Room:
	var id := ""
	var name := ""
	var d := "res"
	var grid := [0, 0]
	var w := 0.0
	var jw := 0.0
	var zr: Array = [10.0, 214.0]
	var floor_y := [0.0, 0.0]
	var cam = null          ## {zoom, mode, follow_height, fill, center, x0, x1, y0, y1}; null = legacy camera
	var painting = null     ## {image, top, height, smooth, layers}
	var light = null        ## raw "lighting" object (view/lighting reads it)
	var blocks: Array[Block] = []
	var props: Array[Prop] = []
	var npcs: Array[Npc] = []
	var enemies: Array[Enemy] = []
	var things := []
	var spawns := {}
	var exits := []
	var triggers := []      ## {d: data, fired, inside, cd_t}
	var encounters := []    ## {d: data, active, ...}
	var disabled = null
	var intro_dialogue = null
	var hero_scale := 1.0
	var enemy_scale := 1.0
	var hide_hero := false
	var hero_sprite = null
	var hero_scene = null
	var hero_outfit = null
	var hero_outfit_until = null
	var hero_idle = null
	var background := []
	var data := {}
