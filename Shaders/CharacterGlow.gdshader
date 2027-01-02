shader_type spatial;
render_mode cull_disabled;

#include "CharacterLight.gdshaderinc"

global uniform float world_time;
uniform float energy = 2.6;

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	float glow = burn(place, FRAGCOORD.xy, IN_SHADOW_PASS);
	vec3 painted = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2));
	float facing = clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = painted * 0.4;
	ROUGHNESS = 0.2;
	EMISSION = painted * energy * (0.45 + 0.75 * facing) * (0.92 + 0.08 * sin(world_time * 3.0 + place.y * 6.0)) + ember.rgb * glow * 6.0;
	strand = vec3(0.0);
}

#include "CharacterLighting.gdshaderinc"
