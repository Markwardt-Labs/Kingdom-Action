"""The ground Highcrown stands on: heights, river, roads and fields as functions of the place, and the pictures painted from them.

One unit is four meters. North, away from the eye, is -Z. The city lies around the origin, the river runs through the foreground."""
import functools
import math

import numpy as np

MIDDLE = np.array([0.0, 60.0])          # of the ground that is painted
SPAN = 960.0                            # how wide it is
CITY = np.array([106.0, 80.0])          # half the width and depth of the city within its walls
KEEP = np.array([24.0, -20.0])          # where the castle stands
FOOT, CROWN = 10.0, 48.0                # height of the hill at the walls and under the castle
LEVEL = -1.3                            # of the water
TEMPLE = np.array([-40.0, 370.0])       # over which the mountain of the temple stands
GATE = math.radians(96)                 # where the gate is in the walls, from +X toward +Z


def rng(seed):
    return np.random.default_rng(seed)


def step(low, high, value):
    t = np.clip((np.asarray(value, float) - low) / (high - low), 0, 1)
    return t * t * (3 - 2 * t)


@functools.cache
def grid(seed):
    turn = rng(seed).uniform(0, 2 * np.pi, (256, 256))
    return np.cos(turn), np.sin(turn)


def noise(x, z, size, seed, octaves=4, gain=0.5):
    """Smooth noise from about -1 to 1, with features of about the given size."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    total, strength, out = 0.0, 1.0, np.zeros(np.broadcast(x, z).shape)
    for octave in range(octaves):
        gx, gz = grid(seed * 101 + octave)
        c, s = math.cos(0.7 * octave), math.sin(0.7 * octave)
        u, v = (x * c - z * s) / size * 2 ** octave + 37.3, (x * s + z * c) / size * 2 ** octave + 71.9
        i, j = np.floor(u).astype(int), np.floor(v).astype(int)
        fu, fv = u - i, v - j
        wu, wv = fu ** 3 * (fu * (fu * 6 - 15) + 10), fv ** 3 * (fv * (fv * 6 - 15) + 10)

        def corner(a, b):
            k, m = (i + a) & 255, (j + b) & 255
            return gx[k, m] * (fu - a) + gz[k, m] * (fv - b)
        out += strength * ((corner(0, 0) * (1 - wu) + corner(1, 0) * wu) * (1 - wv) + (corner(0, 1) * (1 - wu) + corner(1, 1) * wu) * wv)
        total += strength
        strength *= gain
    return out * 1.7 / total


def curve(points, count):
    """A smooth line through points, which may have more than two numbers each."""
    p = np.asarray(points, float)
    p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    out = []
    for t in np.linspace(0, len(points) - 1, count):
        i = min(int(t), len(points) - 2)
        f = t - i
        a, b, c, d = p[i:i + 4]
        out.append(0.5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3))
    return np.array(out)


# x, z and half the width
RIVER = curve([(900, -420, 13), (560, -250, 11), (330, -110, 10), (215, -20, 9.5), (165, 62, 10), (108, 112, 11.5), (42, 128, 13), (-46, 140, 17), (-150, 166, 20), (-290, 172, 18), (-470, 220, 17), (-800, 300, 18)], 240)
BRIDGE = (np.array([31.0, 101.0]), np.array([57.0, 154.0]))
GATEWAY = CITY * [math.cos(GATE), math.sin(GATE)]
ROADS = [
    (curve([GATEWAY, (-9, 92), (4, 101), (20, 99), BRIDGE[0]], 60), 1.5),
    (curve([BRIDGE[1], (62, 172), (44, 196), (16, 214), (6, 244), (22, 284), (14, 340), (20, 420)], 120), 1.5),
    (curve([(62, 172), (110, 178), (170, 158), (250, 150), (350, 90), (460, 60)], 90), 0.9),
    (curve([(-9, 92), (-60, 112), (-120, 104), (-190, 70), (-300, 60), (-470, 20)], 90), 1.0),
    (curve([(16, 214), (-50, 222), (-120, 236), (-230, 226), (-420, 300)], 80), 0.8),
]


def near(x, z, line):
    """How far places are from a line, and how far along it, from zero to one."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    p = np.stack([x.ravel(), z.ravel()], 1)
    a, b = line[:-1, :2], line[1:, :2]
    d = b - a
    size = np.maximum((d ** 2).sum(1), 1e-9)
    best, where = np.full(len(p), 1e9), np.zeros(len(p))
    for k in range(len(a)):
        t = np.clip(((p[:, 0] - a[k, 0]) * d[k, 0] + (p[:, 1] - a[k, 1]) * d[k, 1]) / size[k], 0, 1)
        far = np.hypot(p[:, 0] - a[k, 0] - t * d[k, 0], p[:, 1] - a[k, 1] - t * d[k, 1])
        use = far < best
        best[use], where[use] = far[use], (k + t[use]) / len(a)
    return best.reshape(x.shape), where.reshape(x.shape)


def bank(x, z):
    """How far places are from the edge of the water: below zero in it."""
    far, along = near(x, z, RIVER)
    return far - np.interp(along, np.linspace(0, 1, len(RIVER)), RIVER[:, 2])


def rise(x, z):
    """Where places lie in the city: 0 at the castle, 1 at the walls, more outside. Every such ring is an ellipse."""
    q = np.stack(np.broadcast_arrays(np.asarray(x, float) / CITY[0], np.asarray(z, float) / CITY[1]), -1)
    k = KEEP / CITY
    a, b, c = (k ** 2).sum() - 1, 2 * ((q - k) * k).sum(-1), ((q - k) ** 2).sum(-1)
    return (-b - np.sqrt(np.maximum(b * b - 4 * a * c, 0))) / (2 * a)


def ring(t, angle):
    """The place on a ring of the city."""
    return KEEP * (1 - t) + CITY * t * np.array([math.cos(angle), math.sin(angle)])


def height(x, z, edge=None):
    """Heights of the ground."""
    x, z = np.broadcast_arrays(np.asarray(x, float), np.asarray(z, float))
    edge = bank(x, z) if edge is None else edge
    t = rise(x, z)
    r = np.hypot(x - MIDDLE[0], z - MIDDLE[1])
    rough = noise(x, z, 34, 3)
    y = 1.2 + (4.5 * noise(x, z, 150, 1) + 1.6 * noise(x, z, 46, 2) + 2) * step(4, 70, edge)

    # Hills around the valley, higher to the sides, and the ranges behind them.
    ridge = 1 - np.abs(noise(x + 60 * noise(x, z, 260, 11), z + 60 * noise(x, z, 260, 12), 640, 13, 5, 0.52)) * 2.1
    fine = 1 - np.abs(noise(x, z, 170, 14, 4)) * 2
    y += step(260, 620, r) * (16 + 26 * noise(x, z, 240, 5)) * step(14, 80, edge)
    north = step(500, -500, z)
    y += step(800, 1900, r) * (24 + 215 * np.clip(ridge, 0, 1) ** 1.7 + 30 * fine) * (0.35 + 0.65 * north) * (1 - 0.55 * step(420, 60, np.abs(x + 1150 + z * 0.12)))

    # The hill of the city: a rocky foot below the walls, streets that climb inside, a flat crown.
    hill = FOOT * step(1.36 + 0.13 * rough, 1.02, t)
    hill += (CROWN - FOOT) * (0.62 * step(1.0, 0.16, t) + 0.38 * np.clip((1 - t) / 0.82, 0, 1))
    inside = step(1.5, 1.1, t)
    y = y * (1 - inside) + 1.2 * inside + hill + rough * 1.6 * step(1.02, 1.12, t) * step(1.45, 1.2, t)

    # The way to the gate climbs evenly.
    for (line, width), (low, high) in zip(ROADS[:1], ((FOOT, 1.6),)):
        far, along = near(x, z, line)
        y = np.where(far < 14, y + (low + (high - low) * step(0.05, 0.9, along) - y) * step(width + 7, width + 1, far) * step(1.0, 1.03, t), y)
    return np.where(edge < 7, y + (np.minimum(y, LEVEL - 3.2) - y) * step(1.5, -4, edge), y)


def steepness(x, z):
    d = 1.5
    return np.hypot(height(x + d, z) - height(x - d, z), height(x, z + d) - height(x, z - d)) / (2 * d)


REGIONS = None


def wild(x, z):
    """How little anybody works the ground: one at the foot of the mountain of the temple, from where one looks straight down on it."""
    return step(115, 75, np.hypot(x - TEMPLE[0], z - TEMPLE[1]))


def farmland(x, z, edge, t):
    """Fields: which one a place is in, how far from its border and across its furrows, and how surely there are fields at all."""
    global REGIONS
    if REGIONS is None:
        r = rng(77)
        REGIONS = np.stack([r.uniform(-SPAN / 2, SPAN / 2, 120) + MIDDLE[0], r.uniform(-SPAN / 2, SPAN / 2, 120) + MIDDLE[1], r.uniform(0, np.pi, 120), r.uniform(15, 27, 120), r.uniform(9, 16, 120)], 1)
    first, second, own = np.full(x.shape, 1e9), np.full(x.shape, 1e9), np.zeros(x.shape, int)
    for k, (cx, cz, *_) in enumerate(REGIONS):
        d = np.hypot(x - cx, z - cz)
        closer = d < first
        second = np.where(closer, first, np.minimum(second, d))
        own = np.where(closer, k, own)
        first = np.where(closer, d, first)
    _, _, turn, long, wide = REGIONS[own].transpose(2, 0, 1) if x.ndim == 2 else REGIONS[own].T
    u, v = x * np.cos(turn) + z * np.sin(turn), -x * np.sin(turn) + z * np.cos(turn)
    i, j = np.floor(u / long), np.floor(v / wide)
    border = np.minimum(np.minimum((u / long - i), 1 - (u / long - i)) * long, np.minimum((v / wide - j), 1 - (v / wide - j)) * wide)
    border = np.minimum(border, (second - first) * 0.5)
    which = np.abs(np.sin(own * 12.9898 + i * 78.233 + j * 37.719) * 43758.5453) % 1
    r = np.hypot(x - MIDDLE[0], z - MIDDLE[1])
    sure = step(-0.28, -0.1, noise(x, z, 170, 21, 3)) * step(5, 9, edge) * step(1.42, 1.5, t) * step(440, 380, r) * (1 - wild(x, z))
    return which, border, v, sure


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def color(*rgb):
    return np.array(rgb, float) / 255


def paint(x, z, size):
    """The colors of the ground, before the shader burns it. Size is that of a point of the picture, for the softness of edges."""
    edge = bank(x, z)
    t = rise(x, z)
    y = height(x, z, edge)
    gz, gx = np.gradient(y, size)
    steep = np.hypot(gx, gz)
    broad, brush, grain = noise(x, z, 90, 31, 4), noise(x, z, 13, 32, 3), noise(x, z, 3.2, 33, 2)
    ground = mix(color(104, 134, 48), color(152, 164, 66), step(-0.5, 0.6, broad + 0.35 * brush))
    ground = mix(ground, color(72, 106, 42), step(0.15, 0.6, noise(x, z, 60, 34, 3)) * 0.8)
    heath = mix(color(96, 104, 58), color(136, 112, 84), step(-0.3, 0.5, brush + 0.5 * grain))
    ground = mix(ground, heath, 0.75 * wild(x, z) * step(-0.4, 0.3, noise(x, z, 26, 36, 4)))

    which, border, across, sure = farmland(x, z, edge, t)
    crops = [((222, 182, 78), 0.26, 0.10), ((168, 118, 74), 0.18, 0.30), ((92, 134, 54), 0.2, 0.22), ((196, 176, 92), 0.14, 0.1), ((128, 158, 62), 0.14, 0.08), ((206, 156, 62), 0.08, 0.12)]
    field = ground.copy()
    start = 0.0
    for tone, share, deep in crops:
        use = (which >= start) & (which < start + share)
        rows = 1 + deep * np.sin(across * 2 * np.pi / 1.5)
        field = np.where(use[..., None], color(*tone) * rows[..., None] * (1 + 0.10 * brush[..., None]), field)
        start += share
    ground = mix(ground, field, sure * step(0.35, 0.7, border))
    ground = mix(ground, color(66, 92, 40), sure * step(0.75, 0.35, border) * step(-0.35, 0.1, noise(x, z, 22, 35, 2)))

    rock = mix(color(132, 122, 116), color(196, 180, 156), step(-0.5, 0.6, brush + 0.5 * grain))
    ground = mix(ground, rock, step(0.52, 0.80, steep + 0.22 * brush) * step(2.4, 4.5, edge))
    ground = mix(ground, color(196, 176, 126), step(2.8, 0.6, edge + 0.8 * brush))
    ground = mix(ground, color(70, 84, 66), step(0.3, -1.6, edge))
    streets = mix(color(176, 160, 136), color(150, 136, 116), step(-0.4, 0.4, brush))
    ground = mix(ground, streets, step(1.0, 0.985, t) * step(0.12, 0.2, t) * step(0.62, 0.2, brush + 0.3))
    for line, width in ROADS:
        far = near(x, z, line)[0] + 0.28 * brush
        ground = mix(ground, color(216, 192, 148) * (1 + 0.08 * grain)[..., None], step(width + 0.35, width - 0.2, far) * step(-0.5, 0.5, edge))
        ground = mix(ground, color(188, 160, 112), 0.5 * step(0.2, 0.0, np.abs(np.abs(far) - width * 0.45)) * step(-0.5, 0.5, edge))
    return np.clip(ground * (1 + 0.07 * grain + 0.05 * brush)[..., None], 0, 1)
