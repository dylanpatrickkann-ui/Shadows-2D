extends Node2D
## A canvas item whose drawing is a function of the stage: redrawn only when the stage asks (queue_redraw).

var paint: Callable
var sig: Variant = null     ## what the present drawing was made from (stage.gd, _own)


func _draw() -> void:
	paint.call(self)
