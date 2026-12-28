// Colossal figures: stone laid on from three sides, and over it the fine carving out of a picture that is projected on the front.
// UV are the picture coordinates, vertex color A is how much a point belongs to the front, B is gold inlay.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#include "res://Shaders/LevelCommon.gdshaderinc"

uniform sampler2D albedo_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D normal_texture : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D mask_texture : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D carving_texture : filter_linear_mipmap_anisotropic, repeat_disable;   // R shade, G and B slopes
uniform vec3 carving_right = vec3(1.0, 0.0, 0.0);            // where the right side of the picture points in the world
uniform float carving_depth : hint_range(0.0, 3.0) = 1.0;
uniform float carving_shade : hint_range(0.0, 2.0) = 1.0;
uniform float meters = 6.0;
uniform float normal_depth : hint_range(0.0, 4.0) = 0.8;

varying vec3 world_position;
varying vec3 world_normal;

void vertex() {
	world_position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize(mat3(MODEL_MATRIX) * NORMAL);
	TANGENT = normalize(vec3(NORMAL.y, -NORMAL.x, 0.001));
	BINORMAL = cross(NORMAL, TANGENT);
}

void fragment() {
	vec3 n = normalize(world_normal);
	vec3 w = pow(abs(n), vec3(5.0));
	w /= w.x + w.y + w.z;
	vec3 p = world_position / meters;
	vec2 ux = vec2(-sign(n.x) * p.z, -p.y), uy = vec2(p.x, sign(n.y) * p.z), uz = vec2(sign(n.z) * p.x, -p.y);
	vec3 base = texture(albedo_texture, ux).rgb * w.x + texture(albedo_texture, uy).rgb * w.y + texture(albedo_texture, uz).rgb * w.z;
	vec4 mask = texture(mask_texture, ux) * w.x + texture(mask_texture, uy) * w.y + texture(mask_texture, uz) * w.z;
	vec3 nx = texture(normal_texture, ux).rgb * 2.0 - 1.0, ny = texture(normal_texture, uy).rgb * 2.0 - 1.0, nz = texture(normal_texture, uz).rgb * 2.0 - 1.0;
	vec3 bend = vec3(0.0, nx.y, -sign(n.x) * nx.x) * w.x + vec3(ny.x, 0.0, -sign(n.y) * ny.y) * w.y + vec3(sign(n.z) * nz.x, nz.y, 0.0) * w.z;
	vec3 carving = texture(carving_texture, UV).rgb;
	float front = COLOR.a;
	vec2 slope = (carving.gb * 2.0 - 1.0) * front * carving_depth;
	vec3 bent = normalize(n + bend * normal_depth + carving_right * slope.x + vec3(0.0, 1.0, 0.0) * slope.y);
	NORMAL = normalize((VIEW_MATRIX * vec4(bent, 0.0)).xyz);
	float shade = mix(1.0, clamp(carving.r * 2.0, 0.0, 1.7), front * carving_shade);
	float rough = mask.r;
	float spec;
	vec4 color = vec4(COLOR.r, 0.0, COLOR.b, 0.5);
	vec3 stone = weather(base, color, world_position, n, mask.g, rough, spec);
	ALBEDO = stone * shade;
	ROUGHNESS = rough;
	SPECULAR = spec * min(shade, 1.0);
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.35;
}
