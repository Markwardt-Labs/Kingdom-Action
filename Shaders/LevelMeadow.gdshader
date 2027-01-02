// Grass, ferns and heather on crossed cards, drawn as multimeshes. Vertex color: R how far up, G how much of its color it takes from the ground, B how freely it moves.
// Custom data: R light of the ground it stands on, G chance.
shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_disabled, alpha_to_coverage, world_vertex_coords;

#include "res://Shaders/LevelThin.gdshaderinc"

global uniform float world_time;
uniform sampler2D plants : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float wind = 0.11;
uniform float glow = 0.25;                       // light that falls through from behind
uniform vec4 shade_color : source_color = vec4(0.30, 0.25, 0.42, 1.0);  // what the occluded places drift to
uniform vec2 reach = vec2(48.0, 66.0);           // where it begins to sink into the ground, and where it is gone
uniform vec4 feet[16];                           // who wades through it: place and how wide
uniform int feet_count = 0;

#include "res://Shaders/LevelGrowth.gdshaderinc"

varying flat vec2 own;
varying flat vec3 ground_color;
varying float gust;

void vertex() {
	vec3 origin = MODEL_MATRIX[3].xyz;
	vec3 at = VERTEX;
	own = INSTANCE_CUSTOM.rg;
	ground_color = growing(origin.xz, 0.35 + 0.3 * own.y);

	// The same wind that moves the leaves.
	gust = textureLod(noise_texture, at.xz * 0.02 + world_time * vec2(0.035, 0.02), 0.0).r;
	float sway = sin(world_time * 2.1 + at.x * 1.3 + at.z * 0.9 + own.y * 2.0) * 0.35 + (gust - 0.3) * 2.0;
	float tall = at.y - origin.y;
	at.xz += vec2(0.85, 0.5) * sway * wind * COLOR.b;
	at.y -= abs(sway) * wind * 0.25 * COLOR.b;

	for (int i = 0; i < feet_count; i++) {
		vec3 off = at - feet[i].xyz;
		float close = 1.0 - smoothstep(feet[i].w * 0.35, feet[i].w, length(off.xz));
		close *= COLOR.b * (1.0 - smoothstep(0.5, 1.1, abs(origin.y - feet[i].y)));
		at.xz += normalize(off.xz + vec2(0.001)) * close * 0.24;
		at.y -= max(tall, 0.0) * close * 0.55;
	}

	float gone = smoothstep(reach.x, reach.y, distance(origin, CAMERA_POSITION_WORLD) + own.y * 8.0);
	at.y = mix(at.y, origin.y - 0.05, gone);
	VERTEX = at;
}

void fragment() {
	vec4 t = texture(plants, UV);

	// Drawn small, the picture would thin out.
	vec2 size = vec2(textureSize(plants, 0));
	float wide = max(length(dFdx(UV) * size), length(dFdy(UV) * size));
	ALPHA = clamp(t.a * (1.0 + max(log2(wide), 0.0) * 0.30), 0.0, 1.0);
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	ALPHA_ANTIALIASING_EDGE = 0.3;
	ALPHA_TEXTURE_COORDINATE = UV * size;

	if (makes_way(VERTEX, FRAGCOORD.xy)) {
		discard;
	}

	float light = dot(t.rgb, vec3(0.3, 0.59, 0.11)) / 0.140;
	light *= mix(1.0, light, 0.35);
	vec3 color = mix(t.rgb * 0.70, ground_color * mix(vec3(1.0), t.rgb / max(dot(t.rgb, vec3(0.3, 0.59, 0.11)), 0.02), 0.22) * mix(1.0, light, 0.85), COLOR.g);
	color *= 0.72 + 0.56 * own.y;
	color *= mix(0.30, 1.25, smoothstep(0.0, 0.85, COLOR.r));
	color *= 1.0 + 0.35 * smoothstep(0.52, 0.75, gust) * COLOR.r;
	color *= mix(shade_color.rgb, vec3(1.0), clamp(own.x, 0.0, 1.0));
	ALBEDO = color;
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(vec3(0.0, 1.0, 0.0) + (INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz * 0.2), 0.0)).xyz);
	ROUGHNESS = 1.0;
	BACKLIGHT = color * glow * COLOR.r;
}
