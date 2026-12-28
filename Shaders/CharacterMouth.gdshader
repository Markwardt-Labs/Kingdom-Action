shader_type spatial;

#include "CharacterLight.gdshaderinc"

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	float glow = burn(place, FRAGCOORD.xy, IN_SHADOW_PASS);
	ALBEDO = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)) * 0.85;
	ROUGHNESS = 0.3;
	SPECULAR = 0.4;
	EMISSION = flash.rgb * flash.a + ember.rgb * glow * 6.0;
	strand = vec3(0.0);
}

#include "CharacterLighting.gdshaderinc"
