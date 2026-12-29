// The colors of the meadow, which the ground and the grass on it share, so that the one goes over into the other. Expects noise_texture.
// The last grass of the year: olive where it is damp, then gold and straw, and rust in a few places. The height of the blades decides where one color ends.
vec3 growing(vec2 at, float blades) {
	float broad = textureLod(noise_texture, at * 0.019 + 0.13, 0.0).r;
	float middle = textureLod(noise_texture, at * 0.071 + 0.4, 0.0).g;
	float small = textureLod(noise_texture, at * 0.29 + 0.7, 0.0).b;
	float tone = broad * 0.5 + middle * 0.35 + small * 0.15 + (blades - 0.5) * 0.18;
	vec3 color = mix(vec3(0.050, 0.074, 0.018), vec3(0.088, 0.105, 0.021), smoothstep(0.34, 0.46, tone));
	color = mix(color, vec3(0.158, 0.138, 0.027), smoothstep(0.52, 0.62, tone));
	color = mix(color, vec3(0.235, 0.165, 0.040), smoothstep(0.66, 0.78, tone));
	float rust = smoothstep(0.62, 0.74, textureLod(noise_texture, at * 0.052 + 0.21, 0.0).b + (blades - 0.5) * 0.12);
	return mix(color, vec3(0.150, 0.070, 0.022), rust * 0.55);
}
