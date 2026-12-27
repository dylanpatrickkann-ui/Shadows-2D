extends Node2D
## A canvas item whose drawing is a function of the stage: redrawn only when the stage asks (queue_redraw).

var paint: Callable


func _draw() -> void:
	paint.call(self)
