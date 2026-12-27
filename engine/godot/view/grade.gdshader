shader_type canvas_item;
// Prop colour: room "grade" (saturation, brightness, tint) and prop "haze" (mixed toward the air colour). Alpha is kept.
uniform float saturation = 1.0;
uniform float brightness = 1.0;
uniform vec3 air = vec3(0.73, 0.76, 0.8);
uniform float amount = 0.0;
varying vec4 tint;      // the sprite's modulate: COLOR already holds the sampled texel in fragment()

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	vec3 q = mix(vec3(dot(c.rgb, vec3(0.213, 0.715, 0.072))), c.rgb, saturation) * brightness;
	COLOR = vec4(mix(clamp(q, 0.0, 1.0), air, amount), c.a) * tint;
}
