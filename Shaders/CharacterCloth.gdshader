shader_type spatial;
render_mode cull_disabled;

#include "CharacterLight.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D surface_map : hint_default_white, filter_linear_mipmap;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform float normal_depth = 1.0;
uniform float lift = 0.0;                                    // how deep armor may sink into it, in meters, before it shows

varying vec3 place;

void vertex() {
	place = VERTEX;

	// Armor that comes through for a moment, when a cloak swings behind, stays hidden: only the depth moves toward the viewer,
	// and only for whoever looks at his back, or a beard would sink into the collar.
	vec4 seen = MODELVIEW_MATRIX * vec4(VERTEX, 1.0);
	float behind = smoothstep(0.1, 0.5, -normalize(transpose(mat3(MODELVIEW_MATRIX)) * vec3(0.0, 0.0, 1.0)).z);
	vec4 before = PROJECTION_MATRIX * (seen - vec4(normalize(seen.xyz) * (IN_SHADOW_PASS ? 0.0 : lift * behind), 0.0));
	POSITION = PROJECTION_MATRIX * seen;
	POSITION.z = before.z / before.w * POSITION.w;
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
	EMISSION = rim_glow * edge * rim + flare(ALBEDO, dot(NORMAL, VIEW)) + ember.rgb * glow * 6.0;
	strand = vec3(0.0);
}

#include "CharacterLighting.gdshaderinc"
