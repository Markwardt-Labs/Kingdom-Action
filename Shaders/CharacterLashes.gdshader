shader_type spatial;
render_mode cull_disabled;

#define MATTE

#include "CharacterLight.gdshaderinc"

uniform vec3 tint : source_color = vec3(0.05, 0.025, 0.02);

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	float glow = burn(place, FRAGCOORD.xy, IN_SHADOW_PASS);
	ALBEDO = tint;
	ROUGHNESS = 0.6;
	SPECULAR = 0.0;
	EMISSION = flare(ALBEDO, dot(NORMAL, VIEW)) + ember.rgb * glow * 6.0;
	strand = vec3(0.0);
}

#include "CharacterLighting.gdshaderinc"
