// The air around the capital, shared by everything that is seen of it from far away: the sky, the haze and the light of the fires.
uniform float war : hint_range(0.0, 1.0) = 0.0;               // 0 peace, 1 siege
uniform vec3 home = vec3(0.0);                                // where the middle of the city lies in the world

const vec3 SUN = vec3(-0.828, 0.407, 0.386);                  // toward the sun of AirBook.Peace and Siege
const vec2 MIDDLE = vec2(0.0, 60.0);                          // of the pictures of the ground, as in land.py
const float SPAN = 960.0;

// Colors are painted as they look on the screen. On the rim of a small triangle they come out below zero, which has no power.
vec3 paint(vec3 color) {
	return pow(max(color, vec3(0.0)), vec3(2.2));
}

// The sky low above the land, which is also the color of the haze.
vec3 horizon(vec3 way) {
	vec2 flat_way = normalize(way.xz + vec2(0.00001));
	float sun = clamp(0.5 + 0.5 * dot(flat_way, normalize(SUN.xz)), 0.0, 1.0);
	vec3 peace = mix(vec3(0.42, 0.62, 0.90), vec3(1.10, 0.80, 0.50), pow(sun, 1.5));
	float city = smoothstep(0.35, 1.0, -flat_way.y);
	vec3 siege = mix(vec3(0.040, 0.030, 0.050), vec3(0.215, 0.068, 0.042), city * (0.55 + 0.45 * sun));
	return mix(peace, siege, war);
}

// rgb and how much of it lies over something, for FOG.
vec4 haze(vec3 at, vec3 eye) {
	vec3 way = at - eye;
	float far = length(way);
	float high = max(at.y - home.y, 0.0);
	float thick = mix(0.00034, 0.00100, war) * exp(-high * mix(0.0030, 0.0016, war));
	float amount = 1.0 - exp(-max(far - 120.0, 0.0) * thick);
	return vec4(horizon(way), clamp(amount, 0.0, 0.94));
}

vec3 heaven(vec3 way, sampler2D noise, float time) {
	float up = max(way.y, 0.0);
	vec3 low = horizon(way);
	float sun = max(dot(way, SUN), 0.0);
	vec3 clear = mix(low, vec3(0.065, 0.21, 0.56), 1.0 - exp(-up * 6.0));
	clear += vec3(1.0, 0.62, 0.28) * (pow(sun, 6.0) * 0.45 + pow(sun, 60.0) * 1.2);
	vec3 dark = mix(low, vec3(0.020, 0.014, 0.022), 1.0 - exp(-up * 5.0));
	vec2 place = way.xz / (up + 0.16);
	vec2 drift = vec2(time * 0.0016, 0.0);
	float a = texture(noise, place * 0.085 + drift).r;
	float b = texture(noise, place * 0.23 + drift * 1.7 + a * 0.05).g;
	float c = texture(noise, place * 0.61 + drift * 2.6).b;
	float cloud = a * 0.56 + b * 0.32 + c * 0.12;
	// The same clouds a little toward the sun tell which side of them is lit.
	vec2 ahead = place + normalize(SUN.xz) * 0.22;
	float shade = cloud - (texture(noise, ahead * 0.085 + drift).r * 0.56 + texture(noise, ahead * 0.23 + drift * 1.7 + a * 0.05).g * 0.32 + c * 0.12);
	float fair = smoothstep(0.53, 0.68, cloud) * smoothstep(0.015, 0.14, up);
	vec3 white = mix(vec3(0.66, 0.60, 0.66), vec3(1.25, 1.05, 0.86), clamp(0.55 + shade * 5.0, 0.0, 1.0));
	clear = mix(clear, white, fair * 0.88);
	float smoke = smoothstep(0.30, 0.62, cloud);
	vec3 lit = low * (0.55 + 1.5 * exp(-up * 5.5));
	dark = mix(dark + lit * 0.35 * exp(-up * 3.0), mix(vec3(0.012, 0.009, 0.013), lit, clamp(0.30 + shade * 5.0, 0.0, 1.0)), smoke * smoothstep(0.0, 0.10, up));
	return mix(clear, dark, war);
}

vec2 on_map(vec3 at) {
	return (at.xz - home.xz - MIDDLE) / SPAN + 0.5;
}

// The light of the fires on something, where fire is what the map of the war says.
vec3 firelight(float fire, float high, float seed) {
	float flicker = 0.86 + 0.14 * sin(TIME * 5.3 + seed) * sin(TIME * 3.1 + seed * 1.7);
	return vec3(1.0, 0.27, 0.05) * fire * fire * flicker * exp(-high * 0.05) * war * 1.05;
}
