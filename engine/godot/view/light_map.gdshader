shader_type canvas_item;
// The room light map (design/rules/room-lighting.md), multiplied over what is below: ambient x gradient + shaped, additive
// lights, then negative lights. Same formula as lfxBuildMap(), evaluated per pixel instead of at a quarter of the resolution.
render_mode blend_mul, unshaded;

const int MAX = 48;
uniform int count = 0;
uniform vec3 ambient = vec3(1.0);
uniform vec3 grad_top = vec3(1.0);
uniform vec3 grad_bottom = vec3(1.0);
uniform vec2 grad_y = vec2(0.0, 1.0);
uniform float amount = 1.0;            // influence.background (1 = the whole map)
uniform vec4 pos[MAX];                 // x, y (world), radius, aspect
uniform vec4 col[MAX];                 // rgb x intensity, 1 = linear falloff
uniform vec4 shape[MAX];               // cone direction, cone angle (0 = radial), 1 = negative light, -
varying vec2 world;

void vertex() {
	world = VERTEX;
}

void fragment() {
	float u = clamp((world.y - grad_y.x) / max(1.0, grad_y.y - grad_y.x), 0.0, 1.0);
	vec3 light = ambient * mix(grad_top, grad_bottom, u);
	float neg = 1.0;
	for (int i = 0; i < count; i++) {
		vec2 d = world - pos[i].xy;
		d.y /= pos[i].w;
		float r = length(d) / pos[i].z;
		if (r >= 1.0) continue;
		float f = col[i].a > 0.5 ? 1.0 - r : (1.0 - r * r) * (1.0 - r * r);
		if (shape[i].y > 0.0) {
			float a = atan(d.y, d.x) - shape[i].x;
			a = abs(atan(sin(a), cos(a)));
			if (a > shape[i].y * 0.5) continue;
		}
		if (shape[i].z > 0.5) neg *= 1.0 - clamp(col[i].r * f, 0.0, 1.0);
		else light += min(vec3(1.0), col[i].rgb * f);
	}
	COLOR = vec4(mix(vec3(1.0), clamp(light, 0.0, 1.0) * neg, amount), 1.0);
}
