// A ring that runs outward: the color of it far from its middle, where one is its rim.
uniform vec4 color : source_color = vec4(1.0, 0.8, 0.5, 1.0);
instance uniform float at : hint_range(0.0, 1.0) = 0.0;

float ring(float far) {
	float edge = mix(0.15, 0.95, 1.0 - pow(1.0 - at, 2.0));
	float wide = mix(0.16, 0.05, at);
	float line = smoothstep(edge - wide, edge, far) * smoothstep(edge + 0.03, edge, far);
	float fill = smoothstep(edge, 0.0, far) * 0.18;
	return (line + fill) * color.a * (1.0 - at) * (1.0 - at);
}
