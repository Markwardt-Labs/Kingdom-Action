// Rock and sculpted stone: the texture is laid on from three sides in world space, so it needs no UVs.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#include "res://Shaders/LevelCommon.gdshaderinc"

uniform sampler2D albedo_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_texture : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mask_texture : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float meters = 6.0;                                  // size of one repeat
uniform float normal_depth : hint_range(0.0, 4.0) = 1.0;
uniform vec4 inlay_color : source_color = vec4(0.62, 0.42, 0.12, 1.0);   // gold in the masked places (vertex color B)
uniform bool local_space = false;                            // for things that move

varying vec3 position;
varying vec3 direction;
varying vec3 world_normal;

void vertex() {
	vec3 world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize(mat3(MODEL_MATRIX) * NORMAL);
	position = local_space ? VERTEX : world;
	direction = local_space ? NORMAL : world_normal;
	TANGENT = normalize(vec3(NORMAL.y, -NORMAL.x, 0.001));
	BINORMAL = cross(NORMAL, TANGENT);
}

void fragment() {
	vec3 n = normalize(direction);
	vec3 w = pow(abs(n), vec3(5.0));
	w /= w.x + w.y + w.z;
	vec3 p = position / meters;
	vec2 ux = vec2(-sign(n.x) * p.z, -p.y), uy = vec2(p.x, sign(n.y) * p.z), uz = vec2(sign(n.z) * p.x, -p.y);
	vec3 base = texture(albedo_texture, ux).rgb * w.x + texture(albedo_texture, uy).rgb * w.y + texture(albedo_texture, uz).rgb * w.z;
	vec4 mask = texture(mask_texture, ux) * w.x + texture(mask_texture, uy) * w.y + texture(mask_texture, uz) * w.z;
	vec3 nx = texture(normal_texture, ux).rgb * 2.0 - 1.0, ny = texture(normal_texture, uy).rgb * 2.0 - 1.0, nz = texture(normal_texture, uz).rgb * 2.0 - 1.0;
	// Bend the world normal by the slopes of the three normal maps.
	vec3 bend = vec3(0.0, nx.y, -sign(n.x) * nx.x) * w.x + vec3(ny.x, 0.0, -sign(n.y) * ny.y) * w.y + vec3(sign(n.z) * nz.x, nz.y, 0.0) * w.z;
	vec3 bent = normalize(n + bend * normal_depth);
	if (local_space) {
		NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(bent, 0.0)).xyz);
	} else {
		NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	}
	float rough = mask.r;
	float spec;
	base = mix(base, inlay_color.rgb * (0.55 + 0.9 * mask.g), COLOR.b);
	vec3 color = weather(base, COLOR, position, normalize(world_normal), mask.g, rough, spec);
	ALBEDO = color;
	METALLIC = COLOR.b * metal_scale;
	ROUGHNESS = mix(rough, 0.38, COLOR.b);
	SPECULAR = spec;
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.35;
}
