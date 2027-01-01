shader_type spatial;
render_mode cull_disabled;

#include "CharacterLight.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D surface_map : hint_default_white, filter_linear_mipmap;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform float normal_depth = 1.0;

varying vec3 place;

void vertex() {
	place = VERTEX;
}

void fragment() {
	float glow = burn(place, FRAGCOORD.xy, IN_SHADOW_PASS);
	vec3 surface = texture(surface_map, UV).rgb;
	ALBEDO = texture(albedo_map, UV).rgb;
	AO = mix(1.0, surface.r, 0.7);
	ROUGHNESS = surface.g;
	METALLIC = surface.b;
	SPECULAR = 0.5;
	NORMAL = bend(NORMAL, VERTEX, UV, texture(normal_map, UV).rgb, normal_depth);
	// Where thin cloth folds over, its smoothed normals look away from the viewer, which would shine white.
	NORMAL = normalize(NORMAL + VIEW * max(0.35 - dot(NORMAL, VIEW), 0.0));
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = rim_glow * edge * rim + flash.rgb * flash.a + ember.rgb * glow * 6.0;
	strand = vec3(0.0);
}

#include "CharacterLighting.gdshaderinc"
