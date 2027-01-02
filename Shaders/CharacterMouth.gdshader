shader_type spatial;

#include "CharacterLight.gdshaderinc"

varying vec3 place;
// How much of the gloss and of the light from behind a place catches, which the model gives in its colors: none deep in a mouth.
varying float bared;
#define BARED bared

void vertex() {
	place = VERTEX;
}

void fragment() {
	float glow = burn(place, FRAGCOORD.xy, IN_SHADOW_PASS);
	ALBEDO = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)) * vec3(1.12, 1.03, 0.9);
	ROUGHNESS = 0.3;
	SPECULAR = 0.4;
	EMISSION = flare(ALBEDO, dot(NORMAL, VIEW)) + ember.rgb * glow * 6.0;
	bared = COLOR.a;
	strand = vec3(0.0);
}

#include "CharacterLighting.gdshaderinc"
