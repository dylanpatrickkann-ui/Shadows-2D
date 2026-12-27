shader_type canvas_item;
// The picture as the character sees it (runtime/perception.gd): ghost image, washed-out colour, soft-light tint.
uniform sampler2D screen : hint_screen_texture, filter_linear;
uniform vec4 ghost;        // offset in the screen's own units (x, y), strength
uniform float desaturate;
uniform vec4 tint;         // rgb, strength

vec3 soft_light(vec3 b, vec3 s) {
	vec3 d = mix(((16.0 * b - 12.0) * b + 4.0) * b, sqrt(b), step(0.25, b));
	return mix(b - (1.0 - 2.0 * s) * b * (1.0 - b), b + (2.0 * s - 1.0) * (d - b), step(0.5, s));
}

void fragment() {
	vec3 c = texture(screen, SCREEN_UV).rgb;
	c = mix(c, texture(screen, SCREEN_UV - ghost.xy).rgb, ghost.z);
	c = mix(c, vec3(dot(c, vec3(0.3, 0.59, 0.11))), desaturate);
	c = mix(c, soft_light(c, tint.rgb), tint.a);
	COLOR = vec4(c, 1.0);
}
