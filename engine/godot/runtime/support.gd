extends RefCounted
## What this runtime implements, by the names content uses. tools/godot/coverage.py reads it to say what each level still
## needs; tests fail when a listed name reaches World.gap(). Add a name here in the same change that implements it.

const EFFECTS := ["set_flag", "clear_flag", "sanity", "transfer_marks", "add_marks", "xp", "bark", "checkpoint", "start_encounter", "lead", "start_dialogue",
	"give_item", "take_item", "anim", "end_level", "script", "cinematic", "npc_anim", "enemy_anim", "hero_place", "phone", "closeup", "prop_anim", "objective",
	"board", "fade", "sparks", "event", "quest", "encounter", "status", "allegiance", "clue", "ward", "mist_command", "follower", "ally_action", "route", "catch_up", "memory", "devour", "drill", "blindfold", "background_speed", "perception", "perception_clear", "intrusion", "lighting",
	"appearance", "prefetch_appearance", "expression", "action", "stop_action", "attach", "detach", "paired_action", "end_paired_action"]
const CONDITIONS := ["flag", "not_flag", "marks_gte", "marks_lt", "inventory_empty", "has_item", "not_item", "in_party", "hero", "all", "any", "not", "sanity_lte",
	"quest", "objective", "encounter", "status", "relation", "clues_gte", "follower", "route", "suppressed", "in_mist"]
const SCRIPT_STEPS := ["wait", "walk_to", "move_to", "pose", "face", "go", "prop_move", "hide_hero", "hide_below", "coast_stop", "say", "bark", "branch",
	"sequence", "parallel", "wait_until", "play", "camera_reveal", "marker", "event", "action", "paired_action"]
const CINE_STEPS := ["wait", "hold", "shot", "focus", "focus_between", "follow", "walk", "move", "place", "path", "pose", "face", "prop_frame", "letterbox",
	"portraits", "effects", "end", "sequence", "branch", "parallel", "wait_until", "dialogue", "shake", "restore_camera", "hide", "show", "prop", "prop_move",
	"fade", "transition", "marker", "card", "event", "rig", "rope", "traverse", "light", "beam", "motes", "perception", "perception_clear", "intrusion", "lighting",
	"action", "stop_action", "paired", "end_paired", "appearance", "expression", "attach", "detach", "fog", "ambient"]
## Sound exists in this engine only: the page logs these.
const AUDIO := ["music", "ambience", "sfx", "volume"]
const AI_MOVES := ["hold", "wander", "approach", "keep_distance", "retreat", "strafe", "to_anchor", "dash", "leap", "flee", "follow", "orbit", "shield_line", "to_ward"]
const AI_ACTIONS := ["goto", "attack", "set", "add", "say", "heal", "invulnerable", "cooldown", "face_player", "aggro", "push_player", "hit", "die", "leave",
	"hitstop", "bark", "sparks", "projectile", "zone", "spawn", "teleport", "vfx", "shake",
	"disposition", "guard", "hide", "emerge", "buff", "status", "self_status", "ward", "expose", "barrier", "shield_ally", "heal_ally", "rally", "order", "fly", "illusions", "end_illusions"]
const AI_CONDITIONS := ["player_within", "player_beyond", "player_x_within", "player_depth_within", "hp_below", "hp_above", "player_hp_below", "player_attacking",
	"player_dashing", "player_casting", "player_airborne", "player_elevated", "player_behind_cover", "near_cover", "player_facing", "player_in_area", "phase",
	"state", "attacking", "attack_phase", "var_gte", "var_lte", "allies_gte", "allies_lte", "time_in_state_gte", "fight_time_gte", "hits_taken_gte",
	"hurt_within", "cooldown_ready", "chance", "aggro", "player_speed_gte", "hero_warlock", "provoked", "provoked_by", "disposition", "hidden", "guarding", "airborne",
	"target_is", "ally_hp_below", "has_status", "player_status", "has_barrier", "in_ward", "player_in_ward", "has_ward", "foreseen", "relation_to_hero", "all", "any", "not"]
const AI_SYSTEMS := ["disposition", "guard", "targeting"]
const RESOLUTIONS := ["defeat", "survive", "protect", "escort", "escape", "investigate", "spar"]
## Room fields drawn or simulated. "partial" ones load and play but look or behave differently (design/godot/COMPATIBILITY.md).
const ROOM_FULL := ["painted", "camera", "floor", "spawns", "exits", "triggers", "colliders", "npcs", "encounters", "disabled", "skate", "hero_scale", "enemy_scale",
	"hide_hero", "intro_dialogue", "interactions", "wards", "mist", "hazards", "plates", "stealth", "minds", "trails", "drills", "fog", "vessels", "rigging"]
const UTILITY := ["examine", "telekinesis", "telepathy", "charm", "repair", "arcane", "steal", "strength", "sketch", "scry", "lockpick"]
