shader_type spatial;
render_mode cull_disabled;

#define STRANDS
#include "CharacterLight.gdshaderinc"

uniform sampler2D strand_map : source_color, hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec2 strand_size = vec2(1.0);
uniform vec3 tint : source_color = vec3(1.0);
// How strongly the painted strands darken and lighten the hair.
uniform float strand_depth : hint_range(0.0, 1.0) = 1.0;
// How deep the painted strands are carved into the hair.
uniform float strand_relief : hint_range(0.0, 1.0) = 0.0;

varying vec3 place;
// How much of the gloss and of the light from behind a place catches, which is the alpha of its color: none on the underside of a lock.
varying float bared;
#define BARED bared
varying flat vec3 corner;

void vertex() {
	place = VERTEX;
	corner = COLOR.rgb;
}

float grain_at(vec2 spot) {
	return dot(texture(strand_map, spot).rgb, vec3(0.34));
}

void fragment() {
	float glow = burn(place, FRAGCOORD.xy, IN_SHADOW_PASS);
	// On triangles thinner than a pixel the color is told for a spot beside them and runs away, which would show as a bright dot.
	vec3 color = max(COLOR.rgb, vec3(0.0));
	vec3 change = fwidth(COLOR.rgb);
	color = mix(color, min(color, corner), smoothstep(0.2, 0.5, max(change.r, max(change.g, change.b))));
	vec3 painted = pow(color, vec3(2.2)) * tint;
	vec2 spot = UV * strand_size;
	float grain = grain_at(spot);
	ALBEDO = painted * mix(1.0, clamp(grain * 2.6 + 0.25, 0.0, 2.0), strand_depth);

	if (strand_relief > 0.0) {
		vec2 aside = vec2(0.004, 0.0);
		float slope = clamp((grain_at(spot - aside) - grain_at(spot + aside)) * 3.0, -0.45, 0.45);
		NORMAL = bend(NORMAL, VERTEX, UV, vec3(0.5 + slope, 0.5, 1.0), strand_relief);
		ALBEDO *= mix(1.0, smoothstep(0.22, 0.62, grain) * 0.95 + 0.45, strand_relief);
	}

	bared = clamp(COLOR.a, 0.0, 1.0);
	ROUGHNESS = 0.6;
	SPECULAR = 0.3 * bared;

	// Strands run along the tangent; the painted grain tilts them a little, which breaks the shine up.
	strand = normalize(TANGENT + NORMAL * (grain - 0.35) * 0.5);
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = rim_glow * edge * rim * bared + flare(ALBEDO, dot(NORMAL, VIEW)) + ember.rgb * glow * 6.0;
}

#include "CharacterLighting.gdshaderinc"
