extends RefCounted
## Modular figures (content/rigs/*.rig.json, *.people.json): where every part goes for a motion at a time. Arithmetic only, the same as
## tools/rigfx.py; view/puppet.gd paints it. A figure is looked up by its character name, so an NPC needs nothing special.

const SWAP := {"nl": "fl", "fl": "nl", "na": "fa", "fa": "na", "nt": "ft", "ft": "nt", "nh": "fh", "fh": "nh"}
const SKIN := ["forearm_near", "forearm_far", "hand_near", "hand_far", "foot_near", "foot_far"]
const BARE := ["arm_near", "arm_far", "torso"]
const CLOTH := ["pelvis", "thigh_near", "thigh_far", "calf_near", "calf_far"]

var c                       ## Content
var people := {}            ## character -> {rig, man}
var keys_ := {}


func _init(content) -> void:
	c = content
	for id in c.data.get("RIGPEOPLE", {}):
		var S: Dictionary = c.data["RIGPEOPLE"][id]
		for who in S["people"]:
			people[who] = {"rig": c.data["RIGS"][S["rig"]], "man": S["people"][who]}


func has(who) -> bool:
	return who != null and people.has(who)


func motion(who: String, name: String) -> bool:
	return has(who) and people[who]["rig"]["motions"].has(name)


func _keys(rig: Dictionary, name: String) -> Array:
	var id: String = rig["id"] + "." + name
	if not keys_.has(id):
		var M: Dictionary = rig["motions"][name]
		var K: Array = M["keys"].duplicate()
		if M.get("mirror_half"):
			for q in M["keys"]:
				var o := {}
				for k in q:
					o[SWAP.get(k, k)] = q[k]
				K.append(o)
		keys_[id] = K
	return keys_[id]


static func _mix(a, b, u: float):
	if a is Array:
		return [lerpf(a[0], b[0], u), lerpf(a[1], b[1], u)]
	return a if a is String else lerpf(a, b, u)


## the key frame of a motion t seconds in: between two keys the angles run smoothly from one to the next
func at(who: String, name: String, t: float) -> Dictionary:
	var rig: Dictionary = people[who]["rig"]
	if not rig["motions"].has(name):
		name = "idle"
	var K := _keys(rig, name)
	var loop: bool = rig["motions"][name].get("loop", false)
	var whole := 0.0
	for k in K:
		whole += k["t"]
	var q: float = fposmod(t, whole) if loop else clampf(t, 0.0, whole - K[-1]["t"])
	var i := 0
	while i < K.size() - 1 and q >= K[i]["t"]:
		q -= K[i]["t"]
		i += 1
	var A: Dictionary = K[i]
	var B: Dictionary = K[(i + 1) % K.size()] if loop or i + 1 < K.size() else A
	var u: float = clampf(q / A["t"], 0.0, 1.0)
	u = u * u * (3 - 2 * u)
	var none := {"lean": 0.0, "head": 0.0, "turn": 0.0, "y": 0.0, "na": [0.0, 8.0], "fa": [0.0, 8.0], "nl": [0.0, 0.0], "fl": [0.0, 0.0], "nt": 0.0, "ft": 0.0, "nh": "open", "fh": "open"}
	var out := {}
	for k in none:
		out[k] = _mix(A.get(k, none[k]), B.get(k, none[k]), u)
	return out


func _a(n: String) -> Dictionary:
	return c.kit_frame(n)["anchors"]


static func _v(q) -> Vector2:
	return Vector2(q[0], q[1])


## {parts: [[part, frame, position of its joint, turn]] in paint order, joints: {name: [from, to]}}, facing right, soles at 0, 0
func place(who: String, k: Dictionary) -> Dictionary:
	var rig: Dictionary = people[who]["rig"]
	var man: Dictionary = people[who]["man"]
	var pre: String = rig["prefix"] + man["build"] + "_"
	var lean := deg_to_rad(k["lean"])
	var at_ := {}
	var J := {}
	var T := _a(pre + "torso")
	var neck: Vector2 = -_v(T["end"]).rotated(lean)
	at_["torso"] = [pre + "torso", neck, lean]
	at_["pelvis"] = [pre + "pelvis", Vector2.ZERO, lean * 0.35]
	var head: String = rig["prefix"] + "head_" + man["head"]
	var nod := lean * 0.5 + deg_to_rad(k["head"])
	at_["head"] = [head, neck, nod]
	if man.get("hat"):
		at_["hat"] = [rig["prefix"] + man["hat"], neck + _v(_a(head)["brow"]).rotated(nod), nod]
	var soles := []
	for s in ["near", "far"]:
		var n: String = s[0]
		var p: Vector2 = neck + _v(T["shoulder_" + s]).rotated(lean)
		for q in [["arm_" + s, "arm_" + s, k[n + "a"][0]], ["forearm_" + s, "forearm_" + s, k[n + "a"][1]], ["hand_" + str(k[n + "h"]), "hand_" + s, k[n + "a"][1]]]:
			p = _limb(at_, J, pre + q[0], q[1], p, q[2])
		p = _v(_a(pre + "pelvis")["hip_" + s]).rotated(lean * 0.35)
		for q in [["thigh_" + s, k[n + "l"][0]], ["calf_" + s, k[n + "l"][1]]]:
			p = _limb(at_, J, pre + q[0], q[0], p, q[1])
		var F := _a(pre + "foot_" + s)
		var toe := -deg_to_rad(k[n + "t"])
		at_["foot_" + s] = [pre + "foot_" + s, p, toe]
		for x in [-2.0, F["end"][0]]:
			soles.append(p + Vector2(x, F["sole"][1]).rotated(toe))
	var turn := deg_to_rad(k["turn"])
	if turn != 0.0:
		soles = []
		for n in at_:
			at_[n] = [at_[n][0], at_[n][1].rotated(turn), at_[n][2] + turn]
			soles.append(at_[n][1] + Vector2(0, 4))
		for n in J:
			J[n] = [J[n][0].rotated(turn), J[n][1].rotated(turn)]
	var low := -INF
	for s in soles:
		low = maxf(low, s.y)
	var up := Vector2(0, -low - k["y"])
	var out := []
	for n in rig["order"]:
		if at_.has(n):
			out.append([n, at_[n][0], at_[n][1] + up, at_[n][2]])
	for n in J:
		J[n] = [J[n][0] + up, J[n][1] + up]
	return {"parts": out, "joints": J}


func _limb(at_: Dictionary, J: Dictionary, frame: String, name: String, p: Vector2, ang: float) -> Vector2:
	var e := _v(_a(frame)["end"])
	var r := atan2(e.x, e.y) - deg_to_rad(ang)
	at_[name] = [frame, p, r]
	J[name] = [p, p + e.rotated(r)]
	return J[name][1]


func tint(who: String, part: String) -> Color:
	var rig: Dictionary = people[who]["rig"]
	var man: Dictionary = people[who]["man"]
	var col := Color.WHITE
	if part in SKIN or (part in BARE and rig["shirtless"].has(man["build"])):
		col = Color(man.get("skin", "#ffffff"))
	elif part in CLOTH:
		col = Color(man.get("cloth", "#ffffff"))
	if part.ends_with("_far"):
		var f: float = rig.get("far_shade", 1.0)
		col = Color(col.r * f, col.g * f, col.b * f)
	return col
