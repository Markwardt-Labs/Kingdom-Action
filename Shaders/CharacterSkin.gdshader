shader_type spatial;

#include "CharacterLight.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D surface_map : hint_default_white, filter_linear_mipmap;
uniform sampler2D normal_map : hint_normal, filter_linear_mipmap_anisotropic;
uniform float normal_depth = 1.0;
uniform vec3 tint = vec3(1.0);
uniform vec3 hair_tint : source_color = vec3(0.2, 0.1, 0.05);
uniform float hair_tinted = 0.0;

// How far the left and the right arm are spread or raised.
instance uniform vec2 drawn_out = vec2(0.0);

varying vec3 place;
// What lies in the dark between arm and chest is painted for a hanging arm. This is the color it takes on where the arm draws it into the open, and how much of it. The vertices tell the latter upward from a half for the left arm and downward for the right one.
varying vec4 opened;
// How much of the gloss and of the light from behind a place catches, which is the red of the surface map: none where skin lies between an arm and the chest.
varying float bared;
#define BARED bared

void vertex() {
	place = VERTEX;
	float side = COLOR.a * 2.0 - 1.0;
	opened = vec4(pow(COLOR.rgb, vec3(2.2)), max(side, 0.0) * drawn_out.x + max(-side, 0.0) * drawn_out.y);
}

void fragment() {
	float glow = burn(place, FRAGCOORD.xy, IN_SHADOW_PASS);
	vec3 surface = texture(surface_map, UV).rgb;
	vec3 color = mix(texture(albedo_map, UV).rgb, opened.rgb, opened.a);
	float hairy = surface.b * hair_tinted;
	float light_share = dot(color, vec3(0.3, 0.55, 0.15));
	color = mix(color * tint, hair_tint * (0.35 + light_share * 1.4), hairy);
	ALBEDO = color;
	ROUGHNESS = surface.g;
	SPECULAR = 0.35;
	NORMAL = bend(NORMAL, VERTEX, UV, texture(normal_map, UV).rgb, normal_depth * (1.0 - opened.a));
	bared = surface.r;
	float edge = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = rim_glow * edge * rim * bared + flare(ALBEDO, dot(NORMAL, VIEW)) + ember.rgb * glow * 6.0;
	strand = vec3(0.0);
}

#include "CharacterLighting.gdshaderinc"
