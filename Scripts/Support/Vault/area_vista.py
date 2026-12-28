"""The far view from the forecourt, the path and the camp: the valley, its burning villages, Highcrown on its hill, the mountains.
Only scenery: no collision, no markers. It lies toward +X and +Z."""
from vault_kit import *

NAME = "Vista"
FLOOR = -84.0
CITY = (45.0, 560.0)            # compass from +X toward +Z, distance
HILL = 78.0                     # height of the hill of Highcrown over the valley


def layout(a):
    pass


def at(angle, r):
    t = np.radians(angle)
    return r * np.cos(t), r * np.sin(t)


CX, CZ = at(*CITY)


def land(x, z):
    """Height of the valley and the ranges behind it."""
    r = np.hypot(x, z)
    ang = np.degrees(np.arctan2(z, x))
    p = np.stack([x, np.zeros_like(x), z], -1).reshape(-1, 3)
    hills = fbm(p / 150.0, 4, 31).reshape(x.shape) * 26 + fbm(p / 48.0, 3, 32).reshape(x.shape) * 6
    ridge = 1 - np.abs(fbm(p / 420.0, 2, 33, 0.45).reshape(x.shape)) * 2.4
    fine = 1 - np.abs(fbm(p / 170.0, 2, 34, 0.45).reshape(x.shape)) * 2.0
    s = lambda e0, e1, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - e0) / (e1 - e0), 0, 1))
    near_city = np.abs((ang - CITY[0] + 180) % 360 - 180)
    first = s(620, 980, r + 60 * np.sin(np.radians(ang * 5))) * s(9, 32, near_city)
    second = s(980, 1450, r)
    high = first * (14 + 74 * np.clip(ridge, 0, 1) ** 1.3 + 26 * fine) + second * (40 + 170 * np.clip(ridge, 0, 1) ** 1.4 + 52 * fine)
    high = high * (1 - 0.35 * s(40, 5, near_city))
    # the hill of the city, with a flat crown
    d = np.hypot(x - CX, z - CZ)
    hill = HILL * (1 - s(62, 190, d + 9 * hills / 26))
    river = s(16, 5, np.abs(stream(x, z)))
    y = FLOOR + hills * s(70, 200, r) * (1 - s(150, 60, d)) + high + hill
    return y - river * 7 * (1 - s(700, 900, r)), river, high


def stream(x, z):
    """Distance to the river that winds through the valley, across the view."""
    u = (x * -0.72 + z * 0.69)
    v = (x * 0.69 + z * 0.72)
    return v - (330 + 60 * np.sin(u / 95.0) + 34 * np.sin(u / 41.0 + 1.0)) - 0.12 * u


def terrain(a):
    na, nr = 300, 130
    ang = np.linspace(-72, 172, na + 1)
    r = 62 * (1950 / 62) ** (np.linspace(0, 1, nr + 1))
    A, R = np.meshgrid(ang, r)
    x, z = at(A, R)
    y, river, high = land(x, z)
    v = np.stack([x, y, z], -1).reshape(-1, 3)
    i = (np.arange(nr)[:, None] * (na + 1) + np.arange(na)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + na + 2, i + na + 1], 1), np.stack([i, i + 1, i + na + 2], 1)])
    t = v[f[0]]
    if np.cross(t[1] - t[0], t[2] - t[0])[1] < 0:
        f = f[:, ::-1]
    m = Mesh(v, f, uv=v[:, [0, 2]] / 60)
    up = m.n[:, 1]
    p = v * [1, 0, 1]
    patch = fbm(p / 70.0, 3, 41)
    field = fbm(p / 30.0, 2, 42)
    woods, meadow = np.array([0.045, 0.060, 0.042]), np.array([0.17, 0.145, 0.065])
    rock, snow, water = np.array([0.20, 0.175, 0.20]), np.array([0.62, 0.62, 0.72]), np.array([0.16, 0.20, 0.30])
    c = np.where((patch + 0.4 * field > 0.02)[:, None], woods, meadow * (1 + 0.5 * field[:, None]))
    h = high.reshape(-1)
    bare = np.clip((h - 25) / 60 + (0.86 - up) * 3.0, 0, 1)
    c = c * (1 - bare[:, None]) + rock * bare[:, None]
    cap = np.clip((v[:, 1] - 95 - 40 * patch) / 60, 0, 1) * np.clip((up - 0.45) * 4, 0, 1)
    c = c * (1 - cap[:, None]) + snow * cap[:, None]
    w = river.reshape(-1) * (np.hypot(v[:, 0], v[:, 2]) < 800)
    c = np.where((w > 0.6)[:, None], water, c)
    m.c = np.concatenate([c, bare[:, None]], 1).astype(np.float32)
    # by direction, so that what lies behind the eye is not drawn
    mid = np.degrees(np.arctan2(m.v[m.f].mean(1)[:, 2], m.v[m.f].mean(1)[:, 0]))
    for k in range(6):
        part = m.copy()
        part.f = m.f[(mid >= -72 + k * 41) & (mid < -72 + (k + 1) * 41 + (1 if k == 5 else 0))]
        a.add("Vista", drop_unused(part), chunked=True)


def paint(m, color, tone=0.0, seed=0):
    r = rng(seed)
    m.c[:, :3] = np.array(color) * (1 + r.uniform(-tone, tone))
    m.c[:, 3] = 1.0
    return m


STONE, ROOF, DARK = (0.17, 0.145, 0.17), (0.10, 0.055, 0.06), (0.085, 0.075, 0.095)


def cone(x, z, y, r, h, n=8, color=ROOF, seed=0):
    a = np.linspace(0, 2 * np.pi, n + 1)[:-1]
    polys = [np.array([[x + r * math.cos(p), y, z + r * math.sin(p)], [x + r * math.cos(q), y, z + r * math.sin(q)], [x, y + h, z]]) for p, q in zip(a, np.r_[a[1:], a[:1]])]
    m = soup([p[::-1] for p in polys])
    return paint(m, color, 0.2, seed)


def tower(x, z, y, r, h, seed, spire=1.0, n=8):
    out = [paint(prism(ngon(x, z, r, n), y + h, y - 14), STONE, 0.15, seed), paint(prism(ngon(x, z, r * 1.22, n), y + h + r * 0.55, y + h - r * 0.4), STONE, 0.15, seed + 1)]
    if spire > 0:
        out.append(cone(x, z, y + h + r * 0.55, r * 1.3, r * 3.6 * spire, n, seed=seed + 2))
    else:
        for x1, z1 in ngon(x, z, r * 1.05, 6):          # burnt out: only stumps of the crown
            out.append(paint(prism(ngon(x1, z1, r * 0.22, 4), y + h + r * (0.7 + 0.5 * rng(seed + int(x1)).random()), y + h), DARK))
    return out


def house(x, z, y, w, d, h, yaw, seed):
    b = box(-w / 2, w / 2, -6, h, -d / 2, d / 2)
    roof = soup([np.array(q, float) for q in (
        [(-w / 2, h, d / 2), (w / 2, h, d / 2), (w / 2, h + d * 0.6, 0), (-w / 2, h + d * 0.6, 0)], [(w / 2, h, -d / 2), (-w / 2, h, -d / 2), (-w / 2, h + d * 0.6, 0), (w / 2, h + d * 0.6, 0)],
        [(w / 2, h, d / 2), (w / 2, h, -d / 2), (w / 2, h + d * 0.6, 0)], [(-w / 2, h, -d / 2), (-w / 2, h, d / 2), (-w / 2, h + d * 0.6, 0)])])
    return [paint(b, STONE, 0.3, seed).rot(yaw).move(x, y, z), paint(roof, ROOF, 0.4, seed + 1).rot(yaw).move(x, y, z)]


def card(x, y, z, w, h, seed, color):
    """Upright card that looks at the middle of the walkable part. color is (r, g, b) per corner row: foot, tip."""
    t = math.atan2(x, z)                                   # turned to the origin
    s = np.array([math.cos(t), 0, -math.sin(t)]) * w / 2
    p = np.array([x, y, z])
    rows = 5
    v, uv, c = [], [], []
    for i in range(rows):
        k = i / (rows - 1)
        for q in (-1, 1):
            v.append(p + s * q + [0, h * k, 0])
            uv.append((q * 0.5 + 0.5, k))
            c.append((*color(k), seed))
    f = [g for i in range(rows - 1) for g in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))]
    return Mesh(np.array(v), np.array(f), np.tile([0, 1, 0], (2 * rows, 1)), np.array(uv), np.array(c))


def blaze(x, y, z, w, h, seed, bright=1.0):
    return card(x, y, z, w, h, seed, lambda k: (bright, 0, 1))


def smoke(x, y, z, w, h, seed, thick=1.0, glow=0.5):
    """A leaning column that widens; five steps of a card are enough at this distance."""
    r = rng(int(seed * 999))
    n = 9
    t = math.atan2(x, z)
    s = np.array([math.cos(t), 0, -math.sin(t)])
    lean = r.uniform(0.15, 0.45)
    v, uv, c = [], [], []
    for i in range(n):
        k = i / (n - 1)
        half = w * (0.22 + 0.78 * k ** 0.8) / 2
        mid = np.array([x, y + h * k, z]) + s * (-lean * h * k ** 1.6 + math.sin(k * 7 + seed * 20) * w * 0.10)
        for q in (-1, 0, 1):
            v.append(mid + s * q * half)
            uv.append(((q + 1) * 0.5 * (0.4 + 0.6 * k), k * h / w))
            dense = (0 if q else 1) * min(1, 5 * k + 0.5) * (1 - k ** 2.2) * thick
            c.append((0.8 - 0.7 * k, glow * max(0, 1 - 4.0 * k), dense, seed))
    f = []
    for i in range(n - 1):
        for q in range(2):
            j = i * 3 + q
            f += [(j, j + 1, j + 4), (j, j + 4, j + 3)]
    return Mesh(np.array(v), np.array(f), np.tile([0, 1, 0], (len(v), 1)), np.array(uv), np.array(c))


def windows(x, z, y, r, h, seed, count):
    """Small lit openings on the side of a tower that looks at us."""
    rn = rng(seed)
    out = []
    face = math.atan2(-z, -x)
    for _ in range(count):
        g = face + rn.uniform(-0.9, 0.9)
        px, pz, py = x + (r + 0.15) * math.cos(g), z + (r + 0.15) * math.sin(g), y + rn.uniform(0.2, 0.95) * h
        s = np.array([-math.sin(g), 0, math.cos(g)]) * 0.55
        p = np.array([px, py, pz])
        out.append(Mesh(np.array([p - s, p + s, p + s + [0, 2.4, 0], p - s + [0, 2.4, 0]]), [(0, 1, 2), (0, 2, 3)], np.tile([0, 1, 0], (4, 1)), np.zeros((4, 2)), np.tile([0.8, 0, 0, rn.random()], (4, 1))))
    return out


def highcrown(a):
    """The royal city: a ring of walls, roofs in rows up the hill, the castle on its crown, all of it on fire."""
    r = rng(600)
    ground = lambda x, z: float(land(np.array([x]), np.array([z]))[0][0])
    city, lights, fire, dark = [], [], [], []
    top = FLOOR + HILL
    # the castle
    towers = [(0, 0, 9.5, 74, 1.0), (15, 7, 6.5, 56, 1.0), (-14, 9, 6.5, 50, 0.0), (6, -17, 6.0, 60, 1.0), (-13, -14, 5.5, 46, 1.0), (27, -8, 5.5, 38, 1.0), (-29, 0, 5.5, 34, 1.0), (20, 25, 5.0, 32, 0.0), (-22, 24, 5.0, 30, 1.0), (30, -26, 4.6, 27, 1.0), (-28, -25, 4.6, 27, 1.0), (0, 32, 5.5, 28, 1.0)]
    for i, (x, z, rad, h, spire) in enumerate(towers):
        city += tower(CX + x, CZ + z, top, rad, h, 610 + 5 * i, spire)
        lights += windows(CX + x, CZ + z, top, rad, h, 640 + i, 5)
    for u, v in (((0, 32), (-22, 24)), ((-22, 24), (-29, 0)), ((-29, 0), (-28, -25)), ((-28, -25), (30, -26)), ((30, -26), (27, -8)), ((27, -8), (20, 25)), ((20, 25), (0, 32))):
        d = np.array(v, float) - u
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d) * 1.8
        city.append(paint(prism([(CX + u[0] + n[0], CZ + u[1] + n[1]), (CX + v[0] + n[0], CZ + v[1] + n[1]), (CX + v[0] - n[0], CZ + v[1] - n[1]), (CX + u[0] - n[0], CZ + u[1] - n[1])], top + 17, top - 14), STONE))
    city += house(CX - 2, CZ + 12, top, 34, 18, 30, 45, 660) + house(CX + 5, CZ - 6, top, 24, 15, 36, -45, 662)
    # the walls of the city, half way down the hill
    ring = 128
    for k in range(26):
        g0, g1 = 2 * np.pi * k / 26, 2 * np.pi * (k + 1) / 26
        p, q = (CX + ring * math.cos(g0), CZ + ring * math.sin(g0)), (CX + ring * math.cos(g1), CZ + ring * math.sin(g1))
        y = max(ground(*p), ground(*q))
        n = np.array([math.cos((g0 + g1) / 2), math.sin((g0 + g1) / 2)]) * 1.6
        if k not in (6, 7, 17):                            # breaches
            city.append(paint(prism([(p[0] - n[0], p[1] - n[1]), (p[0] + n[0], p[1] + n[1]), (q[0] + n[0], q[1] + n[1]), (q[0] - n[0], q[1] - n[1])], y + 11, y - 18), STONE, 0.15, k))
        city += tower(p[0], p[1], ground(*p), 3.6, 17, 700 + 5 * k, 1.0 if k % 3 else 0.0, 6)
    for i in range(330):                                   # the roofs
        g, d = r.uniform(0, 2 * np.pi), 40 + 84 * math.sqrt(r.random())
        x, z = CX + d * math.cos(g), CZ + d * math.sin(g)
        city += house(x, z, ground(x, z), r.uniform(6, 13), r.uniform(5, 8), r.uniform(4, 9), math.degrees(-g) + 90 + r.uniform(-14, 14), 900 + 2 * i)
    for i in range(5):                                     # temple towers and guild halls
        g, d = r.uniform(0, 2 * np.pi), r.uniform(60, 100)
        x, z = CX + d * math.cos(g), CZ + d * math.sin(g)
        city += tower(x, z, ground(x, z), 4.0, 30, 1700 + 5 * i, 1.4, 6)
    for i in range(30):                                    # fires, most of them on our side
        g = math.atan2(-CZ, -CX) + r.normal(0, 1.0)
        d = r.uniform(10, 120)
        x, z = CX + d * math.cos(g), CZ + d * math.sin(g)
        s = r.uniform(5, 13)
        fire.append(blaze(x, max(ground(x, z), FLOOR) + (14 if d < 34 else 3), z, s * 1.25, s * 1.6, r.random(), r.uniform(0.35, 0.8)))
    for x, z, w, h, k in ((8, -6, 120, 330, 0.31), (-60, 40, 90, 260, 0.62), (70, -30, 80, 240, 0.12), (30, 60, 100, 280, 0.83)):
        dark.append(smoke(CX + x, top - 4, CZ + z, w, h, k, 1.0, 0.9))
    a.add("VistaCity", merge(city))
    a.add("VistaBlaze", merge(lights + fire))
    a.add("VistaSmoke", *dark)


def villages(a):
    """Farms and hamlets in the valley; the raiders have been in some of them."""
    r = rng(1800)
    ground = lambda x, z: float(land(np.array([x]), np.array([z]))[0][0])
    houses, fire, dark = [], [], []
    for i, (ang, d, burning) in enumerate(((18, 300, 1), (66, 360, 1), (92, 300, 0), (110, 420, 1), (2, 420, 0), (31, 235, 0), (78, 215, 1), (-14, 330, 1), (52, 420, 1))):
        cx, cz = at(ang, d)
        for k in range(11):
            x, z = cx + r.normal(0, 17), cz + r.normal(0, 17)
            houses += house(x, z, ground(x, z), r.uniform(6, 11), r.uniform(5, 7), r.uniform(3, 5), r.uniform(0, 180), 1900 + i * 40 + 2 * k)
        if burning:
            for k in range(4):
                x, z = cx + r.normal(0, 14), cz + r.normal(0, 14)
                s = r.uniform(7, 13)
                fire.append(blaze(x, ground(x, z), z, s * 1.2, s * 1.4, r.random(), r.uniform(0.5, 0.9)))
            dark.append(smoke(cx, ground(cx, cz), cz, r.uniform(45, 70), r.uniform(130, 210), r.random(), 0.85, 0.8))
    a.add("VistaCity", merge(houses))
    a.add("VistaBlaze", merge(fire))
    a.add("VistaSmoke", *dark)


def woods(a):
    """Firs on the near slopes, small enough to give the valley its size."""
    r = rng(2100)
    n = 9000
    ang, d = r.uniform(-60, 150, n), 95 * (640 / 95) ** r.random(n)
    x, z = at(ang, d)
    y, river, high = land(x, z)
    p = np.stack([x, 0 * x, z], -1)
    patch = fbm(p / 70.0, 3, 41) + 0.4 * fbm(p / 30.0, 2, 42)
    use = (patch > 0.0) & (river < 0.1) & (np.hypot(x - CX, z - CZ) > 150) & (stream(x, z) ** 2 > 400)
    out = {}
    for i in np.flatnonzero(use)[:2600]:
        h = r.uniform(9, 17)
        w = h * 0.24
        tint = np.array([0.030, 0.048, 0.036]) * r.uniform(0.7, 1.5)
        key = int((ang[i] + 60) // 42)
        out.setdefault(key, []).extend([cone(x[i], z[i], y[i] + h * 0.12, w, h * 0.6, 5, tint, i), cone(x[i], z[i], y[i] + h * 0.42, w * 0.7, h * 0.58, 5, tint, i)])
    for part in out.values():
        a.add("VistaCity", merge(part))


def mist(a):
    """Veils over the valley floor."""
    r = rng(2300)
    for i, (ang, d, y, w, h) in enumerate(((20, 210, -74, 260, 34), (60, 250, -76, 300, 38), (100, 230, -74, 260, 34), (40, 400, -78, 420, 46), (80, 470, -78, 460, 50), (5, 480, -76, 420, 50), (120, 480, -74, 420, 50),
                                           (45, 700, -70, 760, 90), (85, 780, -66, 760, 100), (0, 760, -66, 700, 100), (130, 760, -62, 640, 100))):
        x, z = at(ang, d)
        t = math.atan2(x, z)
        s = np.array([math.cos(t), 0, -math.sin(t)]) * w / 2
        v, uv, c = [], [], []
        for q in np.linspace(-1, 1, 9):
            for k in (0.0, 0.35, 1.0):
                v.append(np.array([x, y + h * (k - 0.2), z]) + s * q)
                uv.append((q * w / 160, k * h / 70))
                c.append((0.0, 0.0, (1 - abs(q) ** 3) * (0.5 if k == 0 else 0.75 if k < 1 else 0.0), i * 0.37 % 1))
        f = [g for i0 in range(8) for k in range(2) for j in [i0 * 3 + k] for g in ((j, j + 3, j + 4), (j, j + 4, j + 1))]
        a.add("VistaMist", Mesh(np.array(v), np.array(f), np.tile([0, 1, 0], (len(v), 1)), np.array(uv), np.array(c)))


def build(a):
    terrain(a)
    highcrown(a)
    villages(a)
    woods(a)
    mist(a)
