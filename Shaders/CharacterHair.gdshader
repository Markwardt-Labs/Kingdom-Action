shader_type spatial;
render_mode cull_disabled;

#define STRANDS
#include "CharacterLight.gdshaderinc"

uniform sampler2D strand_map : source_color, hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec2 strand_size = vec2(1.0);
uniform vec3 tint : source_color = vec3(1.0);
// How strongly the painted strands darken and lighten the hair.
uniform float strand_depth : hint_range(0.0, 1.0) = 1.0;

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	float glow = burn(place, FRAGCOORD.xy, IN_SHADOW_PASS);
	vec3 painted = pow(max(COLOR.rgb, vec3(0.0)), vec3(2.2)) * tint;
	float grain = dot(texture(strand_map, UV * strand_size).rgb, vec3(0.34));
	ALBEDO = painted * mix(1.0, clamp(grain * 2.6 + 0.25, 0.0, 2.0), strand_depth);
	ROUGHNESS = 0.6;
	SPECULAR = 0.3;

	// Strands run along the tangent; the painted grain tilts them a little, which breaks the shine up.
	strand = normalize(TANGENT + NORMAL * (grain - 0.35) * 0.5);
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = rim_glow * edge * rim + flash.rgb * flash.a + ember.rgb * glow * 6.0;
}

#include "CharacterLighting.gdshaderinc"
