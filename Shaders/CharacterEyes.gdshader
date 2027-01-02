shader_type spatial;

#include "CharacterLight.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 iris_tint = vec3(1.0);
uniform vec4 glow_color : source_color = vec4(0.0);

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	float glow = burn(place, FRAGCOORD.xy, IN_SHADOW_PASS);
	vec4 painted = texture(albedo_map, UV);
	float iris = 1.0 - painted.a;
	ALBEDO = mix(painted.rgb, painted.rgb * iris_tint, iris);
	ROUGHNESS = 0.12;
	SPECULAR = 0.5;
	EMISSION = painted.rgb * 0.05 + glow_color.rgb * glow_color.a * iris + flare(ALBEDO, dot(NORMAL, VIEW)) + ember.rgb * glow * 6.0;
	strand = vec3(0.0);
}

#include "CharacterLighting.gdshaderinc"
