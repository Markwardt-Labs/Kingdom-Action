// Houses, walls, towers and engines of the capital. Vertex color: paint, and in A 0 wall with windows, 0.25 plain wall, 0.5 roof,
// 0.75 wood, 1 glows. UV in units. One more of a thing has in its custom data: shade, how burnt, whether its windows are lit, chance.
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;

#include "res://Shaders/CapitalCommon.gdshaderinc"

uniform sampler2D noise_texture : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D war_map : hint_default_black, filter_linear_mipmap, repeat_disable;
uniform bool floats = false;
uniform bool turns = false;

varying vec3 world;
varying flat vec4 own;

void vertex() {
	own = INSTANCE_CUSTOM;

	if (turns) {
		float a = TIME * own.x + own.a * 6.28;
		mat2 turn = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)));
		VERTEX.xy = turn * VERTEX.xy;
		NORMAL.xy = turn * NORMAL.xy;
	}

	if (floats) {
		VERTEX.x += sin(TIME * 0.04 + own.a * 40.0) * 12.0;
		VERTEX.y += sin(TIME * 1.1 + own.a * 30.0) * 0.05;
	}

	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
}

void fragment() {
	vec3 at = world - home;
	vec3 color = paint(COLOR.rgb);
	float kind = COLOR.a;
	float is_house = 1.0 - smoothstep(0.08, 0.17, kind);
	float is_roof = smoothstep(0.33, 0.42, kind) * (1.0 - smoothstep(0.58, 0.67, kind));
	float is_glow = smoothstep(0.86, 0.95, kind);
	vec3 rough_paint = texture(noise_texture, UV * 0.13 + own.a * 7.0).rgb;
	vec3 stain = texture(noise_texture, at.xz * 0.021 + at.y * 0.017).rgb;
	vec3 roof = color * mix(vec3(0.50, 0.56, 0.66), vec3(1.40, 1.45, 1.10), own.x);
	float rows = 0.5 + 0.5 * sin(UV.y * 15.0);
	float close = 1.0 - smoothstep(0.10, 0.28, fwidth(UV.y));
	roof *= 1.0 - 0.25 * rows * close;
	color = mix(color * mix(0.90, 1.08, own.x), roof, is_roof) * (0.76 + 0.30 * rough_paint.r + 0.22 * stain.g);

	// Windows, which melt into the wall where they get too small to be drawn.
	vec2 grid = UV / vec2(0.72, 1.02);
	vec2 cell = fract(grid) - vec2(0.5, 0.52);
	vec2 wide = fwidth(grid);
	float crisp = 1.0 - smoothstep(0.35, 0.8, max(wide.x, wide.y));
	vec2 hole = smoothstep(vec2(0.17, 0.24) + wide * 0.5, vec2(0.17, 0.24) - wide * 0.5, abs(cell));
	float chance = fract(sin(dot(floor(grid) + own.a * 71.0, vec2(12.99, 78.23))) * 43758.5);
	float window = mix(0.13, hole.x * hole.y, crisp) * is_house * step(0.25, UV.y) * step(0.2, max(chance, 1.0 - crisp));
	color = mix(color, vec3(0.05, 0.05, 0.065), window * 0.8);
	float lit = window * own.z * step(0.45, max(chance, 0.6 * (1.0 - crisp)));

	vec4 state = texture(war_map, on_map(world));
	float burnt = own.y * war;
	float sooty = clamp(burnt * 1.5 + war * (0.55 + 0.45 * smoothstep(0.35, 0.75, stain.r)), 0.0, 1.0);
	color = mix(color, color * vec3(0.30, 0.25, 0.24), sooty * 0.75);
	color = mix(color, vec3(0.012, 0.010, 0.010), smoothstep(0.45, 0.85, burnt + rough_paint.g * 0.35 - 0.15));
	float ember = smoothstep(0.62, 0.80, burnt * (0.25 + 1.05 * rough_paint.b)) * is_roof;
	ALBEDO = color;
	ROUGHNESS = 0.9;
	SPECULAR = 0.25;
	EMISSION = color * 1.3 * firelight(state.g, max(at.y - 46.0, 0.0), own.a * 20.0 + at.x * 0.2)
		+ vec3(1.0, 0.40, 0.09) * lit * war * 1.5 + vec3(1.0, 0.17, 0.02) * ember * war * (0.55 + sin(TIME * 4.0 + own.a * 40.0) * 0.2)
		+ color * is_glow * 5.0;
	FOG = haze(world, CAMERA_POSITION_WORLD);
}
