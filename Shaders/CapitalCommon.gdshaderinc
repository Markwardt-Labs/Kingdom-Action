// The air around the burning capital, shared by everything that is seen of it from far away: the haze and the light of the fires.
global uniform float world_time;                              // the seconds of the world, which stand still with it
uniform float morning : hint_range(0.0, 1.0) = 0.0;           // 0 the night of the storm, 1 the first light after it
uniform vec3 home = vec3(0.0);                                // where the middle of the city lies in the world
uniform float unit = 1.0;                                     // how many meters one unit of the land is
uniform mat3 turn = mat3(1.0);                                // from ways of the world to ways of the land, which faces whoever looks at it

const vec3 SUN = vec3(-0.828, 0.407, 0.386);                  // the side of the sky that glows
const vec2 MIDDLE = vec2(0.0, 60.0);                          // of the pictures of the ground, as in land.py
const float SPAN = 960.0;

// Colors are painted as they look on the screen. On the rim of a small triangle they come out below zero, which has no power.
vec3 paint(vec3 color) {
	return pow(max(color, vec3(0.0)), vec3(2.2));
}

// A place of the world as one of the land.
vec3 landed(vec3 world) {
	return turn * (world - home) / unit;
}

// The sky low above the land, which is also the color of the haze. The way is one of the land.
vec3 horizon(vec3 way) {
	vec2 flat_way = normalize(way.xz + vec2(0.00001));
	float sun = clamp(0.5 + 0.5 * dot(flat_way, normalize(SUN.xz)), 0.0, 1.0);
	float city = smoothstep(0.35, 1.0, -flat_way.y);
	vec3 night = mix(vec3(0.048, 0.030, 0.066), vec3(0.135, 0.046, 0.052), city * (0.55 + 0.45 * sun));
	vec3 light = mix(vec3(0.34, 0.24, 0.30), vec3(0.62, 0.36, 0.27), city * (0.55 + 0.45 * sun));
	return mix(night, light, morning);
}

// rgb and how much of it lies over something, for FOG.
vec4 haze(vec3 at, vec3 eye) {
	vec3 way = turn * (at - eye) / unit;
	float far = length(way);
	float high = max(at.y - home.y, 0.0) / unit;
	float amount = 1.0 - exp(-max(far - 120.0, 0.0) * 0.00100 * exp(-high * 0.0016));
	return vec4(horizon(way), clamp(amount, 0.0, 0.94));
}

vec2 on_map(vec3 at) {
	return (landed(at).xz - MIDDLE) / SPAN + 0.5;
}

// The light of the fires on something, where fire is what the map of the war says.
vec3 firelight(float fire, float high, float seed) {
	float flicker = 0.86 + 0.14 * sin(world_time * 5.3 + seed) * sin(world_time * 3.1 + seed * 1.7);
	return vec3(1.0, 0.27, 0.05) * fire * fire * flicker * exp(-high * 0.05) * 1.05;
}
