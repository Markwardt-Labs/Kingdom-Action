// Far scenery: vertex color is the paint (rgb), A how much of it is rock (0 woods and fields, 1 bare rock).
// Haze comes from the fog of the environment (use aerial perspective, so that it takes the color of the sky).
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;

uniform sampler2D rock_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D green_texture : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform float rock_meters = 130.0;
uniform float green_meters = 55.0;
uniform float painted : hint_range(0.0, 1.0) = 1.0;           // 0: only the vertex color, for buildings and trees

varying vec3 position;
varying vec3 direction;

void vertex() {
	position = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	direction = normalize(mat3(MODEL_MATRIX) * NORMAL);
}

void fragment() {
	vec3 n = normalize(direction);
	vec3 w = pow(abs(n), vec3(3.0));
	w /= w.x + w.y + w.z;
	vec3 p = position / rock_meters;
	vec3 rock = texture(rock_texture, vec2(p.z, -p.y)).rgb * w.x + texture(rock_texture, p.xz).rgb * w.y + texture(rock_texture, vec2(p.x, -p.y)).rgb * w.z;
	vec3 green = texture(green_texture, position.xz / green_meters).rgb;
	float light = dot(mix(green, rock, COLOR.a), vec3(0.3, 0.59, 0.11)) / mix(0.24, 0.40, COLOR.a);
	vec3 cloud = texture(noise_texture, position.xz * 0.0035 + position.y * 0.002).rgb;
	ALBEDO = COLOR.rgb * mix(1.0, light, painted) * (0.7 + 0.6 * cloud.r);
	ROUGHNESS = 1.0;
}
