// Mountain ground: rock on what is steep, dry grass and earth on what is flat, a trodden path where vertex color B says so.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#include "res://Shaders/LevelCommon.gdshaderinc"

uniform sampler2D rock_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_mask : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D earth_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D earth_normal : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D earth_mask : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D green_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform float rock_meters = 9.0;
uniform float earth_meters = 5.0;
uniform float green_meters = 4.0;
uniform vec4 earth_tint : source_color = vec4(0.80, 0.72, 0.68, 1.0);
uniform vec4 green_tint : source_color = vec4(0.95, 0.72, 0.42, 1.0);
uniform float normal_depth : hint_range(0.0, 4.0) = 1.2;
uniform float earth_depth : hint_range(0.0, 4.0) = 0.6;

varying vec3 position;
varying vec3 direction;

void vertex() {
	position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	direction = normalize(mat3(MODEL_MATRIX) * NORMAL);
	TANGENT = normalize(vec3(NORMAL.y, -NORMAL.x, 0.001));
	BINORMAL = cross(NORMAL, TANGENT);
}

void fragment() {
	vec3 n = normalize(direction);
	vec3 w = pow(abs(n), vec3(5.0));
	w /= w.x + w.y + w.z;
	vec3 p = position / rock_meters;
	vec2 ux = vec2(-sign(n.x) * p.z, -p.y), uy = p.xz, uz = vec2(sign(n.z) * p.x, -p.y);
	vec3 rock = texture(rock_texture, ux).rgb * w.x + texture(rock_texture, uy).rgb * w.y + texture(rock_texture, uz).rgb * w.z;
	vec4 rock_m = texture(rock_mask, ux) * w.x + texture(rock_mask, uy) * w.y + texture(rock_mask, uz) * w.z;
	vec3 nx = texture(rock_normal, ux).rgb * 2.0 - 1.0, ny = texture(rock_normal, uy).rgb * 2.0 - 1.0, nz = texture(rock_normal, uz).rgb * 2.0 - 1.0;
	vec3 bend = vec3(0.0, nx.y, -sign(n.x) * nx.x) * w.x + vec3(ny.x, 0.0, -ny.y) * w.y + vec3(sign(n.z) * nz.x, nz.y, 0.0) * w.z;

	vec2 e = position.xz / earth_meters;
	vec3 earth = texture(earth_texture, e).rgb * earth_tint.rgb;
	vec4 earth_m = texture(earth_mask, e);
	vec3 en = texture(earth_normal, e).rgb * 2.0 - 1.0;
	vec3 big = texture(noise_texture, position.xz * 0.045).rgb;
	vec3 mid = texture(noise_texture, position.xz * 0.27).rgb;
	vec3 green = texture(green_texture, position.xz / green_meters).rgb * green_tint.rgb * (0.7 + 0.6 * big.g);

	// The trodden middle of the way is bare; beside it the grass comes in, in patches.
	float trodden = smoothstep(0.35, 0.75, COLOR.b + (mid.r - 0.5) * 0.7);
	float grown = (1.0 - trodden) * smoothstep(0.38, 0.62, big.r * 0.55 + mid.b * 0.45 + (0.5 - earth_m.g) * 0.25);
	vec3 soft = mix(earth * mix(1.0, 0.86, trodden), green, grown);
	float steep = smoothstep(0.80, 0.62, n.y + (rock_m.g - 0.5) * 0.35 + (mid.g - 0.5) * 0.25);
	steep *= 1.0 - trodden * 0.85;

	vec3 base = mix(soft, rock, steep);
	float height = mix(earth_m.g, rock_m.g, steep);
	bend = mix(vec3(en.x, 0.0, -en.y) * earth_depth / normal_depth, bend, steep);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + bend * normal_depth), 0.0)).xyz);
	float rough = mix(0.94, rock_m.r, steep);
	float spec;
	ALBEDO = weather(base, COLOR, position, n, height, rough, spec);
	ROUGHNESS = rough;
	SPECULAR = spec * 0.7;
	AO = COLOR.r;
	AO_LIGHT_AFFECT = 0.3;
}
