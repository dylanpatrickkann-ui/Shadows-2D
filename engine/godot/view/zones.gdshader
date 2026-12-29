shader_type canvas_item;
render_mode unshaded, blend_disabled;
// Light zones (rooms' lighting.zones; design/rules/room-lighting.md): what a place does to the picture inside a soft ellipse, or
// everywhere: take its colour, darken it, shift its hue, lay a veil over it. In that order, zone after zone, like the page.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
uniform int count = 0;
uniform vec4 place[8];     // x, y, radius, aspect; radius 0: everywhere
uniform vec4 amount[8];    // desaturate, darken, tint, wash
uniform vec4 tint[8];      // colour; a = 1: hue only
uniform vec4 wash[8];
varying vec2 at;

void vertex() { at = VERTEX; }

float lum(vec3 c) { return dot(c, vec3(0.3, 0.59, 0.11)); }

vec3 set_lum(vec3 c, float l) {
	c += l - lum(c);
	float m = lum(c), n = min(min(c.r, c.g), c.b), x = max(max(c.r, c.g), c.b);
	if (n < 0.0) { c = m + (c - m) * m / (m - n); }
	if (x > 1.0) { c = m + (c - m) * (1.0 - m) / (x - m); }
	return c;
}

vec3 set_sat(vec3 c, float s) {
	float n = min(min(c.r, c.g), c.b), x = max(max(c.r, c.g), c.b);
	return x > n ? (c - n) * s / (x - n) : vec3(0.0);
}

void fragment() {
	vec3 c = texture(screen, SCREEN_UV).rgb;
	for (int i = 0; i < count; i++) {
		float k = 1.0;
		if (place[i].z > 0.0) {
			float d = length((at - place[i].xy) * vec2(1.0, 1.0 / place[i].w)) / place[i].z;
			k = d >= 1.0 ? 0.0 : (d < 0.55 ? mix(1.0, 0.75, d / 0.55) : mix(0.75, 0.0, (d - 0.55) / 0.45));
		}
		if (k <= 0.0) { continue; }
		vec4 a = clamp(amount[i], 0.0, 1.0) * k;
		c = mix(c, vec3(lum(c)), a.x);
		c *= 1.0 - a.y;
		float s = max(max(c.r, c.g), c.b) - min(min(c.r, c.g), c.b);
		c = mix(c, set_lum(tint[i].a > 0.5 ? set_sat(tint[i].rgb, s) : tint[i].rgb, lum(c)), a.z);
		c = mix(c, wash[i].rgb, a.w);
	}
	COLOR = vec4(c, 1.0);
}
