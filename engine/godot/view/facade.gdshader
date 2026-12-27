shader_type canvas_item;
// Room "grade" over a composed street or interior: saturation, brightness, then a flat tint. Works on flat colours and sprites alike.
uniform float saturation = 1.0;
uniform float brightness = 1.0;
uniform vec3 air = vec3(1.0);
uniform float amount = 0.0;

void fragment() {
	vec3 q = mix(vec3(dot(COLOR.rgb, vec3(0.213, 0.715, 0.072))), COLOR.rgb, saturation) * brightness;
	COLOR.rgb = mix(clamp(q, 0.0, 1.0), air, amount);
}
