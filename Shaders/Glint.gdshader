shader_type spatial;
render_mode blend_add, unshaded, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;

// A star that flashes on a weapon. It stands a little before what it is on, and looks as large from afar as from near.
uniform vec4 color : source_color = vec4(1.0, 0.55, 0.2, 1.0);
instance uniform float strength = 0.0;

void vertex() {
	vec3 to_eye = CAMERA_POSITION_WORLD - MODEL_MATRIX[3].xyz;
	float far = length(to_eye);
	float size = max(0.35, far * 0.16) * (0.35 + 0.65 * strength);
	vec3 place = MODEL_MATRIX[3].xyz + to_eye / far * min(0.35, far * 0.5);
	MODELVIEW_MATRIX = VIEW_MATRIX * mat4(vec4(normalize(INV_VIEW_MATRIX[0].xyz) * size, 0.0), vec4(normalize(INV_VIEW_MATRIX[1].xyz) * size, 0.0), vec4(normalize(INV_VIEW_MATRIX[2].xyz), 0.0), vec4(place, 1.0));
}

void fragment() {
	vec2 at = abs(UV * 2.0 - 1.0);
	float rays = smoothstep(1.0, 0.0, at.x + at.y * 14.0) + smoothstep(1.0, 0.0, at.y + at.x * 14.0);
	float core = smoothstep(0.34, 0.0, length(at));
	ALBEDO = (color.rgb * rays * 2.2 + mix(color.rgb, vec3(1.0), 0.6) * core * core * 3.0) * strength;
}
