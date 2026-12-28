// A painted level surface with baked UVs, shared by the shader for everything and the one for what the camera can run into.

#include "res://Shaders/LevelCommon.gdshaderinc"

uniform sampler2D albedo_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_texture : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mask_texture : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;   // R roughness, G height, B metal
uniform vec2 uv_scale = vec2(1.0);
uniform float normal_depth : hint_range(0.0, 4.0) = 1.0;
uniform vec4 glow_color : source_color = vec4(0.0, 0.0, 0.0, 1.0);  // light in the masked places (vertex color B)
uniform float glow_energy = 0.0;
uniform float hollow : hint_range(0.0, 1.0) = 0.0;           // dark holes in the masked places (skulls)
uniform bool own_space = false;                              // weathering sticks to the thing, for things that move
#ifdef NEAR
#include "res://Shaders/LevelThin.gdshaderinc"
#endif

varying vec3 world_position;
varying vec3 world_normal;

void vertex() {
	UV *= uv_scale;
	world_position = own_space ? VERTEX : (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = own_space ? NORMAL : normalize(mat3(MODEL_MATRIX) * NORMAL);
}

void fragment() {
#ifdef NEAR
	if (!IN_SHADOW_PASS && makes_way(VERTEX, FRAGCOORD.xy)) {
		discard;
	}
#endif

	vec4 mask = texture(mask_texture, UV);
	float rough = mask.r;
	float spec;
	vec3 color = weather(texture(albedo_texture, UV).rgb, COLOR, world_position, normalize(world_normal), mask.g, rough, spec);
	ALBEDO = color * (1.0 - hollow * COLOR.b);
	NORMAL_MAP = texture(normal_texture, UV).rgb;
	NORMAL_MAP_DEPTH = normal_depth;
	METALLIC = mask.b * metal_scale;
	ROUGHNESS = rough;
	SPECULAR = spec;
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.35;
	EMISSION = glow_color.rgb * glow_energy * COLOR.b;
}
