"""Outside: the facade, the forecourt, the mountain path and the pilgrims' camp."""
from vault_rooms import *
from vault_layout import *
from vault_sculpt import relief
import sowing
import masons_kit
import masons_way

NAME = "Outside"

_path = np.array([(0.0, 0.0, 24.0)] + PATH)


# Pillars of the old colonnade: x, z and where they are broken off (None: whole).
PILLARS = [(-12.2, 7.0, None), (12.2, 7.0, 3.1), (-12.2, 12.5, 2.2), (12.2, 12.5, None), (-12.2, 18.0, None), (12.2, 18.0, 1.4)]


def along_path(x, z):
    """Distance to the center line of the path, its height there, and the side (+1 is the valley side)."""
    p = np.stack([np.asarray(x, float), np.asarray(z, float)], axis=-1)
    best = np.full(p.shape[:-1], 1e9)
    height = np.zeros(p.shape[:-1])
    side = np.ones(p.shape[:-1])
    for a, b in zip(_path[1:-1], _path[2:]):
        pa, pb = np.array([a[0], a[2]]), np.array([b[0], b[2]])
        d = pb - pa
        t = np.clip(((p - pa) @ d) / (d @ d), 0, 1)
        q = pa + t[..., None] * d
        e = np.linalg.norm(p - q, axis=-1)
        near = e < best
        cross = d[0] * (p[..., 1] - pa[1]) - d[1] * (p[..., 0] - pa[0])
        best = np.where(near, e, best)
        height = np.where(near, a[1] + t * (b[1] - a[1]), height)
        side = np.where(near, np.where(cross < 0, 1.0, -1.0), side)
    return best, height, side


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def ridge_line(z):
    """x of the ridge that runs beside the path; the camp opens to the valley on its +X and +Z side."""
    return np.interp(z, [-10, 24, 33, 43, 50, 56, 62, 74, 90], [0, 0, 0, 0, -6, -16, -22, -26, -30])


def feet(x, z):
    """Height of the walkable ground next to (x, z) and the distance to it."""
    dp, hp, _ = along_path(x, z)
    dp = np.maximum(dp - PATH_HALF, 0)
    dc = np.maximum(np.hypot(x - CAMP[0], z - CAMP[2]) - CAMP_RADIUS, 0)
    # The broad steps: a ramp from the forecourt down to the path.
    ds = np.maximum(np.maximum(np.abs(x) - STEPS_HALF, 0), np.maximum(24.0 - z, z - PATH[0][2]))
    ds = np.maximum(ds, 0)
    hs = np.clip((z - 24.0) / (PATH[0][2] - 24.0), 0, 1) * PATH[0][1]
    df = np.hypot(np.maximum(np.abs(x) - 14.0, 0), np.maximum(z - 24.0, 0))
    d = np.stack([dp, dc, ds, df])
    h = np.stack([hp, np.full_like(hp, CAMP[1]), hs, np.zeros_like(hp)])
    near = d.min(0)
    w = np.exp(-(d - near) * 1.6) * np.where(d <= near + 1e-9, 1.0, np.clip(near / 1.0, 0, 1))
    return (h * w).sum(0) / w.sum(0), near


def ground(x, z):
    """Height of the mountain at (x, z). Flat on the walkable ground, steep beyond it: up on the -X side, down on the +X side."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    base, near = feet(x, z)
    up = smooth(4.0, -4.0, x - ridge_line(z))
    rise = 1.75 * near + 0.06 * near ** 2
    fall = -1.9 * near - 0.05 * near ** 2
    return base + np.maximum(rise * up + fall * (1 - up), -60.0)


def strip(points, y, width, height, sink=0.6):
    """A chain of closed prisms along a line of (x, z) points with ground heights."""
    out = []
    p = np.array(points, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    n = np.stack([t[:, 1], -t[:, 0]], axis=1) * width / 2
    for i in range(len(p) - 1):
        pts = [p[i] - n[i], p[i] + n[i], p[i + 1] + n[i + 1], p[i + 1] - n[i + 1]]
        out.append(prism(pts, [y[i] + height, y[i] + height, y[i + 1] + height, y[i + 1] + height],
                         [y[i] - sink, y[i] - sink, y[i + 1] - sink, y[i + 1] - sink]))
    return out


def valley_wall():
    """Line of the low ruined wall at the valley side of the path, with its ground heights."""
    pts, ys = [], []
    line = _path[1:]
    for i in range(len(line) - 1):
        a, b = line[i], line[i + 1]
        n = max(2, int(np.hypot(*(b - a)[[0, 2]]) / 1.5))
        for k in range(n):
            q = a + (b - a) * k / n
            pts.append(q)
    pts.append(line[-1])
    pts = np.array(pts)
    flat = pts[:, [0, 2]]
    for _ in range(3):
        flat[1:-1] = (flat[:-2] + 2 * flat[1:-1] + flat[2:]) / 4
    t = np.gradient(flat, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    out = flat + np.stack([-t[:, 1], t[:, 0]], axis=1) * -(PATH_HALF + 0.25)
    return [tuple(p) for p in out], list(pts[:, 1])


def camp_rim():
    """Arc of the camp that is open to the valley (from the path around the +Z side to the rock)."""
    pts = []
    for ang in np.arange(-22, 118, 7.0):       # 0 is +X, 90 is +Z
        a = math.radians(ang)
        pts.append((CAMP[0] + (CAMP_RADIUS - 0.4) * math.cos(a), CAMP[2] + (CAMP_RADIUS - 0.4) * math.sin(a)))
    return pts


def layout(a):
    # Facade with the portal 6 wide and 8 high.
    a.solid("Walls", box(-20, -3, -1.2, 22, -0.6, 0), box(3, 20, -1.2, 22, -0.6, 0), box(-3, 3, 8, 22, -0.6, 0))
    a.solid_box("Floor", -3, 3, -1.2, 0, -1.2, 0)
    a.solid_box("Floor", -14, 14, -2.5, 0, 0, 24)
    a.solid("Floor", prism([(-STEPS_HALF, 24), (STEPS_HALF, 24), (STEPS_HALF, PATH[0][2]), (-STEPS_HALF, PATH[0][2])], [0, 0, PATH[0][1], PATH[0][1]], -4))
    # The mountain as a height field; the forecourt, the steps and the camp lie in it.
    step = 1.0
    xs = np.arange(-44, 34 + step, step)
    zs = np.arange(0, 88 + step, step)
    X, Z = np.meshgrid(xs, zs)
    H = ground(X, Z)
    inside = (np.abs(X) <= 13.01) & (Z <= 23.01)
    H = np.where(inside, -0.5, H)
    steps = (np.abs(X) <= STEPS_HALF - 0.99) & (Z > 23.01) & (Z <= PATH[0][2] - 0.6)
    H = np.where(steps, H - 0.3, H)
    v = np.stack([X, H, Z], axis=-1).reshape(-1, 3)
    w, h = len(xs), len(zs)
    i = (np.arange(h - 1)[:, None] * w + np.arange(w - 1)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + w, i + w + 1], 1), np.stack([i, i + w + 1, i + 1], 1)])
    a.solid("Ground", Mesh(v, f))
    # Between the western slope and the parapets, above and beside the steps, lie notches in which someone gets stuck: they are filled up to the top of the walls, unseen.
    def fill(xs, zs, top):
        x, z = np.meshgrid(np.array(xs, float), np.array(zs, float))
        y = np.maximum(ground(x, z) + 0.02, top(x, z))
        w = len(xs)
        i = (np.arange(len(zs) - 1)[:, None] * w + np.arange(w - 1)[None]).reshape(-1)
        a.solid("Ground", Mesh(np.stack([x, y, z], axis=-1).reshape(-1, 3), np.concatenate([np.stack([i, i + w, i + w + 1], 1), np.stack([i, i + w + 1, i + 1], 1)])))
    wall = lambda x, z: np.where(x > -6.5, 1.0 + PATH[0][1] * (z - 24) / (PATH[0][2] - 24), -9.0)
    fill(range(-14, -5), (24, 25), lambda x, z: np.where(z < 24.5, 1.0, wall(x, z)))
    fill((-7, -6), (25, 26, 27, 28, 29), wall)
    # Where the ground falls away: low walls beside the path and at the forecourt, and at the camp only an unseen one, so that nothing stands before the view.
    line, ys = valley_wall()
    a.solid("Parapets", *strip(line[:-1], ys[:-1], 0.5, 1.0))
    rim = camp_rim()
    a.solid("Parapets", *strip(rim, [CAMP[1]] * len(rim), 0.7, 1.0))
    a.solid_box("Parapets", 13.4, 14, -1, 1.0, 0, 24)
    a.solid_box("Parapets", STEPS_HALF, 14, -1, 1.0, 23.4, 24)
    a.solid_box("Parapets", -14, -STEPS_HALF, -1, 1.0, 23.4, 24)
    a.solid("Parapets", *strip([(STEPS_HALF - 0.2, 24.0), (STEPS_HALF - 0.2, 28.4)], [0, PATH[0][1]], 0.5, 1.0), *strip([(-STEPS_HALF + 0.2, 24.0), (-STEPS_HALF + 0.2, 28.4)], [0, PATH[0][1]], 0.5, 1.0),
            *strip([(STEPS_HALF - 0.2, 28.4), (3.4, 29.6)], [PATH[0][1], PATH[0][1] - 0.1], 0.5, 1.0))
    # The piers of the portal and the old pillars beside the forecourt.
    a.solid("Walls", box(-6.2, -3, -0.2, 8, 0, 0.45), box(3, 6.2, -0.2, 8, 0, 0.45))
    a.solid("Pillars", *[prism(ngon(x, z, 0.8), 6 if top is None else top, -0.2) for x, z, top in PILLARS])
    # Camp: ring of stones, two logs, the shrine wall at its mountain side. The first log is turned so that who sits on it faces the camera of the main menu, which looks toward the capital: 47 degrees from +X toward +Z. It lies farther out than the other so that the flames stay out of that picture.
    x, y, z = CAMP
    a.solid("Camp", prism(ngon(x, z, 0.75), y + 0.3, y - 0.2))
    for k, (ang, turned, r) in enumerate(((26, 47, 3.1), (150, 150, 2.6))):
        c, t = math.radians(ang), math.radians(turned)
        px, pz = x + r * math.cos(c), z + r * math.sin(c)
        tx, tz = -math.sin(t) * 1.1, math.cos(t) * 1.1
        nx, nz = math.cos(t) * 0.27, math.sin(t) * 0.27
        a.solid("Camp", prism([(px + tx + nx, pz + tz + nz), (px + tx - nx, pz + tz - nz), (px - tx - nx, pz - tz - nz), (px - tx + nx, pz - tz + nz)], y + 0.45, y - 0.2))
        a.marker(f"Log_{k + 1}", (px, y, pz), -math.degrees(math.atan2(tz, tx)))
    a.solid("Camp", prism([(-27.4, 58.2), (-26.4, 57.4), (-24.2, 60.8 - 7.0), (-25.0, 53.2)], y + 3.4, y - 0.5))
    # The opening of the masons above the facade: its crag, the rock around it, and the sill from which one leaps.
    masons_way.solids(a, "outside")
    y = masons_kit.LOFT[1]
    half, z0, z1 = masons_kit.SILL
    a.solid_box("Floor", -2.4, 2.4, y - 1.2, y, masons_kit.MOUTH_Z, 0.0)
    a.solid_box("Floor", -half - 0.25, half + 0.25, y - 0.5, y, z0, z1)
    xs, ys = np.array([-24, -16, -10, -4.2, 4.2, 10, 16, 24.0]), np.array([22, 27.3, 36.3, 42, 50.0])
    for i in range(len(xs) - 1):
        for k in range(len(ys) - 1):
            if (i, k) != (3, 1):
                z = masons_way.cliff_z(ys[k:k + 2])
                v = np.array([[xs[i], ys[k], z[0]], [xs[i + 1], ys[k], z[0]], [xs[i + 1], ys[k + 1], z[1]], [xs[i], ys[k + 1], z[1]]])
                a.solid("Cliff", Mesh(v, np.array([[0, 1, 2], [0, 2, 3]])))
    a.marker("Campfire", CAMP)
    a.marks("Torch", [(-4.6, 3.6, 0.95), (4.6, 3.6, 0.95)], 1)
    a.marks("Brazier", [(-7.5, 1.45, 3.4), (7.5, 1.45, 3.4), (-5.4, 1.45, 22.4), (5.4, 1.45, 22.4)], 1)
    with a.at("After"):
        a.marks("Fall", [(-8.0, 18.0, 1.5), (6.0, 20.0, 1.5)], 1)


# ------------------------------------------------------------------------------------------------- the art

OUTER = {"WallBlocks": "OuterBlocks", "Stone": "OuterStone", "Statue": "OuterStatue"}


def outer(parts):
    """The same stones, but in the weather."""
    return [(OUTER.get(m, m), g) for m, g in parts]


def grown(x, z):
    """Height of the mountain as it is seen: exactly the collision where one can walk, crags beyond it.
    Farther up it leans back into slopes, farther down it runs out to the floor of the valley."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    h = ground(x, z)
    base, near = feet(x, z)
    beyond = np.maximum(near - 6.0, 0)
    wide = 4.0 + 1.5 * beyond
    up = smooth(1.0, -1.0, (x - ridge_line(z) + 0.75 * beyond) / wide)
    rise = 1.75 * np.minimum(near, 6.0) + 0.06 * np.minimum(near, 6.0) ** 2 + 1.05 * beyond
    fall = -1.9 * near - 0.05 * np.minimum(near, 20.0) ** 2
    far = base + np.maximum(rise * up + fall * (1 - up), -140.0)
    h = h + (far - h) * smooth(3.0, 9.0, near)
    p = np.stack([x, h * 0.6, z], -1).reshape(-1, 3)
    value, d1, d2 = cells(p / 5.5 + fbm(p / 6.0, 2, 3)[:, None] * 0.4, 21)
    crack = np.clip((d2 - d1) / 0.25, 0, 1)
    crag = (value * crack * 1.7 + 1.6 * fbm(p / 16.0, 3, 5) - 0.35 * (1 - crack)).reshape(np.shape(x))
    big = 17.0 * fbm(p / 60.0, 3, 9).reshape(np.shape(x))
    return h + crag * smooth(0.7, 5.0, near) * (0.8 + 0.02 * near) + big * smooth(14.0, 45.0, near)


def away(x, z):
    """Distance to the nearest place where one can walk."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    dp, _, _ = along_path(x, z)
    dc = np.hypot(x - CAMP[0], z - CAMP[2]) - CAMP_RADIUS
    ds = np.maximum(np.abs(x) - STEPS_HALF, np.maximum(24.0 - z, z - PATH[0][2]))
    df = np.maximum(np.abs(x) - 14.0, z - 24.0)
    return np.maximum(np.minimum(np.minimum(dp - PATH_HALF, dc), np.minimum(ds, df)), 0)


def clouds(x, z, meters, seed, octaves=2):
    """Soft chance from about -1 to 1 that changes over so many meters."""
    x, z = np.asarray(x, float), np.asarray(z, float)
    return fbm(np.stack([x / meters, x * 0 + seed * 0.37, z / meters], -1).reshape(-1, 3), octaves, seed).reshape(x.shape)


def trodden(x, z):
    """How bare the ground is worn: a winding track in the middle of the way and on to the fire, and the place around it."""
    dp, _, _ = along_path(x, z)
    a, b = np.array(PATH[-1])[[0, 2]], np.array(CAMP)[[0, 2]]
    t = np.clip(((x - a[0]) * (b - a)[0] + (z - a[1]) * (b - a)[1]) / ((b - a) @ (b - a)), 0, 1)
    track = np.minimum(dp, np.hypot(x - a[0] - t * (b - a)[0], z - a[1] - t * (b - a)[1])) + 0.55 * clouds(x, z, 2.6, 71)
    fire = np.hypot(x - CAMP[0], z - CAMP[2]) + 0.8 * clouds(x, z, 2.2, 72)
    return np.maximum(smooth(1.35, 0.35, track), smooth(4.1, 2.5, fire))


def fertile(x, z):
    """How much grass covers the ground: all of it where nobody treads, but for a few bare patches and what lies far up the slopes."""
    patch = 0.42 * clouds(x, z, 3.4, 77) + 0.26 * clouds(x, z, 1.1, 78)
    return np.clip(1.12 - 1.25 * trodden(x, z) + patch - 0.05 * np.maximum(away(x, z) - 4.0, 0), 0, 1)


def grid(xs, zs, height, drop=None):
    X, Z = np.meshgrid(xs, zs)
    H = height(X, Z)
    w, h = len(xs), len(zs)
    i = (np.arange(h - 1)[:, None] * w + np.arange(w - 1)[None]).reshape(-1)
    f = np.concatenate([np.stack([i, i + w, i + w + 1], 1), np.stack([i, i + w + 1, i + 1], 1)])
    v = np.stack([X, H, Z], -1).reshape(-1, 3)
    if drop is not None:
        c = v[f].mean(1)
        f = f[~drop(c[:, 0], c[:, 2])]
    m = Mesh(v, f, uv=v[:, [0, 2]] / 5.0)
    m.c[:, 1] = fertile(X, Z).reshape(-1)
    m.c[:, 2] = trodden(X, Z).reshape(-1)
    return drop_unused(m)


def cut_up(m, size=14.0):
    """Splits a large sheet into tiles, so that what is not seen is not drawn."""
    c = m.v[m.f].mean(1)
    key = np.floor(c[:, [0, 2]] / size).astype(int)
    _, which = np.unique(key, axis=0, return_inverse=True)
    which = which.reshape(-1)
    out = []
    for k in range(which.max() + 1):
        part = m.copy()
        part.f = m.f[which == k]
        out.append(drop_unused(part))
    return out


# The even grid of the ground one can touch.
NEAR = np.arange(-44, 34.01, 0.5), np.arange(0, 88.01, 0.5)


def ground_art(a):
    inside = lambda x, z: (np.abs(x) < 13.6) & (z < 23.7) | (np.abs(x) < 5.4) & (z > 23.6) & (z < 28.0)
    a.near = cut_up(grid(*NEAR, lambda x, z: grown(x, z), inside))
    a.add("Ground", *a.near)
    # The far slopes, coarse: everything that can be seen beyond the part one can touch.
    hole = lambda x, z: (x > -44) & (x < 34) & (z > 0) & (z < 88)
    far = grid(np.concatenate([np.arange(-122, -44, 3.0), np.arange(-44, 34, 2.0), np.arange(34, 100, 3.0)]),
               np.concatenate([np.arange(-10, 0, 2.5), np.arange(0, 88, 2.0), np.arange(88, 180, 3.5)]), lambda x, z: grown(x, z) - 0.05, hole)
    far.f = far.f[~((np.abs(far.v[far.f].mean(1)[:, 0]) < 21) & (far.v[far.f].mean(1)[:, 2] < 0.5))]
    a.add("Ground", *cut_up(drop_unused(far), 45.0))


def cliff(a):
    """The mountain face into which the vault is cut."""
    x0, x1, y0 = -96.0, 88.0, -72.0

    def base(x, y):
        side = np.maximum(np.abs(x) - 20.0, 0)
        z = -0.7 + 2.4 * smooth(0.5, 9.0, side) - 0.36 * np.maximum(y - 23.0, 0) - 0.33 * np.clip(y - 12.0, 0, 11.0) * smooth(3.0, 22.0, side)
        z = z + 0.16 * np.maximum(-2.0 - y, 0)                       # the foot of the wall comes forward
        return z - 0.75 * np.maximum(x - 40.0, 0) + 0.25 * np.maximum(-x - 45.0, 0)

    def p(s, t):
        x = x0 + s * (x1 - x0)
        top = 47.0 + 17.0 * fbm(np.stack([x / 26.0, x * 0, x * 0 + 4.0], -1), 3, 8) - 0.35 * np.maximum(x - 30, 0) + 0.3 * np.maximum(-x - 20, 0)
        high = 50.0 + 5.0 * fbm(np.stack([x / 9.0, x * 0 + 2.0, x * 0], -1), 3, 9) - 0.008 * x * x      # over the opening of the masons the mountain goes on
        top = np.maximum(top, np.where(np.abs(x) < 45, high, -99))
        y = y0 + t * (top - y0)
        return np.stack([x, y, base(x, y)], -1)

    def keep(q):
        side = np.maximum(np.abs(q[:, 0]) - 19.6, 0)
        up = np.maximum(q[:, 1] - 23.0, 0)
        gap = np.where((q[:, 1] > -1) & (q[:, 1] < 23.5) | (np.abs(q[:, 0]) > 19.6), np.where(np.abs(q[:, 0]) > 19.6, side, up), np.maximum(up, np.maximum(-1.0 - q[:, 1], 0)))
        opening = smooth(4.0, 11.0, np.hypot(q[:, 0], q[:, 1] - 31.5))      # calm around the opening, so that the crag covers it
        return (0.18 + 0.82 * smooth(0.0, 6.0, gap)) * (0.08 + 0.92 * opening)

    n = np.array([0, 0.25, 1.0]) / math.hypot(0.25, 1.0)
    m = rock_sheet(p, 150, 104, lambda s, t: np.tile(n, (len(s), 1)), 3.6, 7.0, 61, keep=keep, fine=0.45)
    c = m.v[m.f].mean(1)
    m.f = m.f[~((np.abs(c[:, 0]) < 19.3) & (c[:, 1] > -0.9) & (c[:, 1] < 21.5))]
    c = m.v[m.f].mean(1)
    m.f = m.f[~((np.abs(c[:, 0]) < 3.9) & (c[:, 1] > 27.9) & (c[:, 1] < 34.9))]
    a.add("Mountain", *cut_up(drop_unused(m), 40.0))


def facade(a):
    holes = [Hole(0, 6.0, 8.0, 0, False, 0.0), Hole(0, 18.0, 21.6, 9.4, False, 0.0)] + [Hole(s * 12.5, 3.2, 12.6, 0.9, True, 0.3) for s in (-1, 1)]
    a.put(outer(wall(-20, 20, -0.6, 22, 5, 1.12, (1.5, 3.0), holes=holes, rough=0.06, bevel=0.08)))
    # The sill of the great doors, and what closes the joint between facade and gatehall.
    for k, (u, v) in enumerate(((-3.1, -1.15), (-1.15, 0.95), (0.95, 3.1))):
        a.add("OuterStone", stone(u + 0.006, v - 0.006, -0.9, 0.012, -1.26, 0.03, 0.035, 0.0, 351 + k))
    for s in (-1, 1):
        u, v = sorted((s * 3.13, s * 3.6))
        a.add("OuterBlocks", stone(u, v, -0.3, 8.4, -0.8, -0.45, 0.03, 0.0, 356 + s))
    a.add("OuterBlocks", stone(-3.4, 3.4, 8.13, 8.6, -0.8, -0.45, 0.03, 0.0, 358))
    a.add("OuterStone", stone(-STEPS_HALF, STEPS_HALF, -1.0, -0.12, 23.6, 24.12, 0.03, 0.0, 359))      # under the edge of the forecourt
    # The portal: two piers with a chain running up and over, a lintel of one stone.
    for s in (-1, 1):
        cs = []
        r = rng(30 + s)
        ys = np.linspace(-0.3, 7.72, 8)
        for i in range(7):
            cut = r.uniform(4.2, 5.0)
            for u, v in ((3.0, cut), (cut, 6.2)):
                u, v = sorted((s * u, s * v))
                cs.append(corners_of(u + 0.006, v - 0.006, ys[i] + 0.006, ys[i + 1] - 0.006, -0.62, 0.40 + r.uniform(-0.02, 0.03)))
        a.add("OuterBlocks", hexas(np.array(cs), 0.07, 31 + s))
        a.add("Trim", run([(s * 6.24, 0.44), (s * 2.98, 0.44)][::s], 0, p_base(0.75), "roll", seed=3))
        a.add("Trim", sweep(p_plain(0.62, 0.07), [(s * 3.12, y, 0.42) for y in np.linspace(0.5, 7.7, 8)][::-s], (0, 0, 1), v=TRIM["chain"][:2], repeat=0.62 * TRIM["chain"][2]))
        # what carries the lintel
        a.put(outer(corbel(s * 4.6, 8.02, 0.40, 0, 0.62, 3.0, 0.62, 33 + s, 2)))
        a.add("Trim", rosette_wall(s * 5.35, 5.6, 0.43, 1.15), rosette_wall(s * 5.35, 2.2, 0.43, 1.15))
    a.add("OuterStone", stone(-6.7, 6.7, 8.0, 9.12, -0.62, 0.86, 0.10, 0.02, 35))
    a.add("Trim", sweep(p_plain(0.78, 0.05), [(x, 8.17, 0.87) for x in np.linspace(-6.5, 6.5, 14)], (0, 0, 1), v=TRIM["chain"][:2], repeat=0.78 * TRIM["chain"][2]))
    a.add("Trim", cornice([(6.85, -0.1), (6.85, 0.86), (-6.85, 0.86), (-6.85, -0.1)][::-1], 9.1, 0.55, seed=4))
    # Orvane breaking his chain.
    a.put([(m, g.move(0, 15.55, -0.22)) for m, g in relief("Facade", 18.1, 12.2, 2.5, 3, "StatueFacade")])
    a.add("Trim", frame_rect(-9.05, 9.05, 9.75, 21.6, 0.62, "knot", 0.10, 0.10, 0.9))
    # Giant pilasters, and between them chains as heavy as those that held him.
    for i, x in enumerate((-19.35, -15.2, -9.95 - 0.55, 9.95 + 0.55, 15.2, 19.35)):
        base = -0.6
        a.put(outer(pilaster(x, base, 20.9, 1.45, 0.42, 40 + i, "knot")))
    for s in (-1, 1):
        x = s * 12.5
        a.put(outer([("WallBlocks", arch(3.2, 12.6, 0.62, 1.0, 0.9, 50 + s, out=0.16).move(x, 0, 0)), *[(m, g.move(x, 0, -0.62)) for m, g in wall(-1.7, 1.7, 0.7, 14.5, 52 + s, 1.1, (1.0, 1.8), depth=0.05, back=False)],
                     ("WallBlocks", blocks_along(4.4, 0.5, 0.92, -0.6, 0.34, 0, 1.5, 54 + s).move(x - 2.2, 0, 0))]))
        a.add("Trim", archivolt(3.2 + 1.36, 12.6, 0.5, "chain", 0.07, 0.10, base=0.9).move(x, 0, 0))
        ring = [(x + 0.62 * math.cos(t), 12.3 + 0.62 * math.sin(t), 0.12) for t in np.linspace(0, 2 * math.pi, 25)[:-1]]
        a.add("OuterStatue", tube(ring, 0.16, 10, closed=True), boulder(1.2, 1.2, 0.9, 55 + s, 22, 40).move(x, 12.95, -0.25))
        end = 1.5 if s < 0 else 5.4
        a.add("OuterStatue", chain([(x, y, 0.02) for y in np.linspace(11.95, end, 12)], 1.75, 1.05, 0.17, 9, 9))
    top = [(20.0, 0.0), (-20.0, 0.0)][::-1]
    a.add("Trim", cornice([(x, 0.0) for x in np.linspace(-20, 20, 25)], 21.75, 1.7, seed=6))
    # The attic: worn blocks and the sun of the Founder.
    for y, half in ((23.3, 17.5), (24.3, 9.0), (25.3, 4.6)):
        a.add("OuterBlocks", blocks_along(2 * half, y - 0.05, y + 1.0, -2.2, 0.35 - (y - 23.3) * 0.12, 0, 2.2, int(y), 0.10, 0.05).move(-half, 0, 0))
    for x in (-19.35, -15.2, 15.2, 19.35):
        a.add("OuterStone", soup(polyhedron([((0, -1, 0), 0.0), ((1, 0.42, 0), 0.72), ((-1, 0.42, 0), 0.72), ((0, 0.42, 1), 0.72), ((0, 0.42, -1), 0.72)], 6)).move(x, 23.25, -0.3))
    rays = []
    for k in range(16):
        far = 1.75 if k % 2 == 0 else 1.25
        rays.append(soup(polyhedron([((1, 0, 0), far), ((-1, 0, 0), -0.5), ((0.13, 1, 0), 0.24), ((0.13, -1, 0), 0.24), ((0, 0.7, 1), 0.17), ((0, -0.7, 1), 0.17), ((0, 0, -1), 0.1)], 4)).rot(0, 0, k * 22.5))
    sun = merge(rays + [lathe([(0.95 * math.cos(t), 0.42 * math.sin(t)) for t in np.linspace(math.pi / 2, 0, 7)], 28).rot(0, 90)])
    a.add("Gold", project(harden(sun, 35), 2.0).move(0, 25.0, 0.45))


def forecourt(a):
    a.add("Flagstones", floor(-14, -3.4, 0, 24, 0, 4.4), floor(3.4, 14, 0, 24, 0, 4.4))
    # The way of the pilgrims: great slabs worn by feet.
    r = rng(90)
    cs, z = [], 0.0
    while z < 24 - 0.01:
        d = min(r.uniform(1.3, 2.1), 24 - z)
        d = d if 24 - z - d > 0.8 else 24 - z
        cut = sorted(r.uniform(-1.6, 1.6, 1)) if r.random() < 0.6 else [-1.3 + r.uniform(-0.3, 0.3), 1.2 + r.uniform(-0.3, 0.3)]
        xs = [-3.4, *cut, 3.4]
        for u, v in zip(xs[:-1], xs[1:]):
            c = corners_of(u + 0.012, v - 0.012, -0.35, 0.0, z + 0.012, z + d - 0.012)
            c[:, 1] += np.where(c[:, 1] > -0.1, r.uniform(-0.022, 0.012, 8), 0)
            cs.append(c)
        z += d
    a.add("OuterStone", hexas(np.array(cs), 0.045, 91, skip=(BOTTOM,), wear=0.9))
    a.add("Rubble", floor(-3.5, 3.5, 0, 24, -0.09, 3.0))
    a.add("Trim", ring_border(0, 12, 3.3, 0.012, 0.62, "chain", 64), ring_border(0, 12, 1.35, 0.012, 0.42, "rosette", 32))
    a.add("OuterStone", disc(0, 12, 0.96, 0.02, 3, 32, 2.0))
    a.add("Gold", merge([soup(polyhedron([((1, 0, 0), 0.86 if k % 2 == 0 else 0.62), ((-1, 0, 0), -0.24), ((0.16, 0, 1), 0.14), ((0.16, 0, -1), 0.14), ((0, 1, 0.5), 0.04), ((0, 1, -0.5), 0.04), ((0, -1, 0), 0.0)], 3)).rot(k * 22.5) for k in range(16)]).move(0, 0.02, 12))
    for s in (-1, 1):
        a.add("Trim", border(min(s * 3.5, s * 13.3), max(s * 3.5, s * 13.3), 0.6, 23.3, 0, 0.5, "knot"))
    # Sunken and lifted slabs, broken edges.
    lifted = []
    for i in range(46):
        x, z = r.uniform(-13, 13), r.uniform(1.5, 23)
        if abs(x) < 4.6:
            continue
        w, d = r.uniform(0.5, 1.1), r.uniform(0.5, 0.9)
        lifted.append(stone(-w / 2, w / 2, -0.12, 0.028, -d / 2, d / 2, 0.035, 0.05, 700 + i).rot(r.uniform(0, 360), r.uniform(-1.2, 1.2), r.uniform(-1.2, 1.2)).move(x, 0, z))
    a.add("OuterStone", lifted)
    # What carries the forecourt over the valley, and its low walls.
    a.put(outer(wall(-24, 0, -16, 0, 95, 1.0, (1.3, 2.4), rough=0.07)), 14.0, 0, 0, 90)
    for x0, x1 in ((5.9, 14.0), (-14.0, -5.9)):
        a.put(outer(wall(x0, x1, -12, 0, 97 + int(x0), 1.0, (1.3, 2.4), rough=0.07)), 0, 0, 24.0, 0)
    for z in (3.0, 9.5, 16.0, 22.5):
        a.put(outer([("WallBlocks", blocks_along(1.5, -14, -0.9, -0.2, 0.95, 0, 1.5, int(z * 3), 0.1).move(-0.75, 0, 0)), ("Stone", blocks_along(1.7, -0.95, -0.55, -0.2, 1.1, 0, 1.7, int(z * 5), 0.08).move(-0.85, 0, 0))]), 14.0, 0, z, 90)
    a.put(outer(parapet((13.45, 0.1), (13.45, 23.9), 0, 0, 101, 0.98, 0.5)))
    a.put(outer(parapet((14.0, 23.45), (6.1, 23.45), 0, 0, 102, 0.98, 0.5)))
    a.put(outer(parapet((-6.1, 23.45), (-14.0, 23.45), 0, 0, 103, 0.98, 0.5)))
    # Pillars of the old colonnade, most of them broken.
    for i, (x, z, top) in enumerate(PILLARS):
        a.put(outer(column(x, z, 0, 7.4 if top is None else 7.4, 0.62, 110 + i, "chain", None, broken=top)))
    x, z, _ = PILLARS[1]
    for k, (dx, dz, yaw) in enumerate(((-1.2, 1.9, 35), (-2.0, 3.4, 70))):
        drum = lathe([(0.0, 0.62), (0.52, 0.62), (0.58, 0.55), (0.58, -0.55), (0.52, -0.62), (0.0, -0.62)], 14, repeat=2.0)
        a.add("OuterStone", drum.rot(0, 90, 0).rot(yaw).move(x + dx * np.sign(x) * -1 * 0.0 + (0.1 if x > 0 else -0.1), 0.52, z + dz + k * 0.2))


def stairs(a):
    a.put(outer(flight(11.2, 4.4, 1.6, 120, 1.4, ())), 0, 0, 24.0)
    a.put(outer(parapet((5.55, 24.0), (5.55, 28.4), 0, -1.6, 121, 0.98, 0.5)))
    a.put(outer(parapet((-5.55, 28.4), (-5.55, 24.0), -1.6, 0, 122, 0.98, 0.5)))
    a.put(outer(parapet((5.8, 28.4), (3.4, 29.6), -1.6, -1.7, 123, 0.9, 0.45, posts=False)))


def way(a):
    """The mountain path: half sunk slabs, a tumbled wall on the valley side, waystones on the other."""
    r = rng(130)
    slabs = []
    for a0, b0 in zip(_path[1:-1], _path[2:]):
        n = int(np.hypot(*(b0 - a0)[[0, 2]]) / 0.62)
        for k in range(n):
            q = a0 + (b0 - a0) * (k + r.random()) / n
            x, z = q[0] + r.normal(0, 0.95), q[2] + r.normal(0, 0.4)
            y = float(ground(np.array([x]), np.array([z]))[0])
            s = r.uniform(0.35, 0.85)
            m = boulder(s * 1.5, 0.22, s * 1.1, 900 + len(slabs), 12, 26)
            m.c[:, 1] = 0.8
            slabs.append(m.rot(r.uniform(0, 360)).move(x, y - 0.055, z))
    a.add("OuterStone", slabs)
    line, ys = valley_wall()
    stones = []
    for i in range(len(line) - 2):
        p, q = np.array(line[i]), np.array(line[i + 1])
        yaw = math.degrees(math.atan2(-(q - p)[1], (q - p)[0]))
        length = np.linalg.norm(q - p)
        for row, (y, h) in enumerate(((0.12, 0.5), (0.52, 0.42), (0.86, 0.26))):
            if row == 2 and r.random() < 0.45 or row == 1 and r.random() < 0.12:
                continue
            count = 2 if length > 1.0 else 1
            for k in range(count):
                t = (k + 0.5 + r.uniform(-0.08, 0.08)) / count
                c = p + (q - p) * t
                m = fragment(length / count * 1.06, h * 1.12, 0.62 - 0.08 * row, 1000 + i * 9 + row * 3 + k, 1, 0.07)
                stones.append(m.rot(yaw + r.uniform(-7, 7), r.uniform(-4, 4), r.uniform(-4, 4)).move(c[0], ys[i] + (ys[i + 1] - ys[i]) * t + y, c[1]))
    a.add("OuterBlocks", stones)
    for i, (k, off) in enumerate(((1, -2.75), (3, -2.85), (5, -2.9))):
        p, q = _path[k + 1], _path[min(k + 2, len(_path) - 1)]
        d = (q - p)[[0, 2]] / np.linalg.norm((q - p)[[0, 2]])
        x, z = p[0] + d[1] * off * -1 * -1, p[2] - d[0] * off * -1 * -1
        x, z = p[0] + d[1] * off, p[2] - d[0] * off
        if away(np.array([x]), np.array([z]))[0] < 0.2:
            x, z = p[0] - d[1] * off, p[2] + d[0] * off
        waystone(a, x, float(grown(np.array([x]), np.array([z]))[0]) - 0.3, z, math.degrees(math.atan2(p[0] - x, p[2] - z)), 140 + i)


def waystone(a, x, y, z, yaw, seed):
    r = rng(seed)
    body = soup(polyhedron([((0, 1, 0.15), 2.55), ((0.3, 1, 0), 2.62), ((0, -1, 0), 0.4), ((1, 0.06, 0), 0.52), ((-1, 0.07, 0), 0.50), ((0, 0.03, 1), 0.27), ((0, 0.04, -1), 0.27),
                            ((0.8, 0.8, 0), 1.98), ((1, 0, 1), 0.52), ((-1, 0, 1), 0.52), ((1, 0, -1), 0.5), ((-1, 0, -1), 0.5)], 6))
    body.c[:, 1] = 0.7
    parts = [("OuterStatue", project(harden(body, 32), 3.0)), ("Trim", rosette_wall(0, 1.72, 0.235, 0.62)),
             ("Trim", sweep(p_plain(0.34, 0.02), [(-0.44, 0.95, 0.255), (0.0, 0.95, 0.255), (0.44, 0.95, 0.255)], (0, 0, 1), v=TRIM["chain"][:2], repeat=0.34 * TRIM["chain"][2]))]
    tilt = r.uniform(-5, 5)
    a.put([(m, g.rot(0, 0, tilt)) for m, g in parts], x, y, z, yaw)


def camp(a):
    cx, cy, cz = CAMP
    r = rng(150)
    # The ring around the fire, sunk into the earth.
    a.add("OuterStone", ring_blocks(cx, cz, 1.55, 2.0, cy - 0.3, cy + 0.045, 15, 175, 0.05, 0.03))
    # The ruined shrine.
    p, q = (-26.95, 57.85), (-24.55, 53.45)
    length = math.dist(p, q)
    parts = [("WallBlocks", blocks_along(length + 0.3, -0.5, 0.34, -0.62, 0.62, 0, 1.3, 180, 0.08).move(-0.15, 0, 0))]
    for k, (y0, y1, u, v) in enumerate(((0.34, 0.95, 0, length), (0.95, 1.55, 0, length), (1.55, 2.15, 0, length), (2.15, 2.75, 0, length - 0.9), (2.75, 3.35, 0.2, length - 2.0), (3.35, 3.85, 0.9, length - 3.0))):
        for z0, z1 in ((-0.46, 0.02), (0.02, 0.46)):
            for s, (e, f) in enumerate(((u, 1.62), (3.38, v)) if y1 < 2.8 and z0 > 0 else ((u, v),)):
                if f - e > 0.3:
                    parts.append(("WallBlocks", blocks_along(f - e, y0, y1, z0, z1, 0, 0.95, 181 + k * 7 + s + (3 if z0 > 0 else 0), 0.06, 0.03).move(e, 0, 0)))
    parts += [("WallBlocks", arch(1.5, 1.75, 0.34, 0.62, 0.34, 190, out=0.12, jambs=True).move(2.5, 0, 0.34)), ("Trim", rosette_wall(2.5, 1.75, 0.03, 1.05)),
              ("Trim", sweep(p_plain(0.36, 0.02), [(x, 0.62, 0.03) for x in (1.76, 2.5, 3.24)], (0, 0, 1), v=TRIM["chain"][:2], repeat=0.36 * TRIM["chain"][2])),
              ("Stone", stone(1.55, 3.45, 0.30, 0.46, 0.2, 1.05, 0.04, 0.01, 191))]
    # offerings
    for k, x in enumerate((1.85, 2.0, 2.2, 2.75, 3.05, 3.2)):
        h = r.uniform(0.10, 0.28)
        parts.append(("Bone", tube([(x, 0.45, 0.72 + 0.12 * (k % 3)), (x, 0.46 + h, 0.72 + 0.12 * (k % 3))], [0.05, 0.042], 8, scale=0.6)))
    parts += [("Iron", chain(smooth_path([(1.7, 0.50, 0.98), (2.1, 0.49, 0.9), (2.5, 0.49, 1.0), (2.8, 0.42, 1.08), (2.9, 0.2, 1.14)], 4), 0.16, 0.10, 0.018))]
    a.put(outer(between(parts, p, q, cy)))
    a.add("OuterBlocks", *rubble(-24.6, -22.6, 51.9, 53.6, cy, cy + 0.8, 195, 9, (0.4, 0.95)))
    a.add("OuterBlocks", *[g.move(-27.2, cy + 0.25, 59.2) for g in (fragment(0.9, 0.7, 0.7, 197, 2), fragment(0.6, 0.45, 0.5, 198, 2).move(0.9, -0.1, 0.5))])
    # The mat of the pilgrims: beams of a fallen roof against the rock.
    for k, (u, v) in enumerate((((-28.2, cy + 0.1, 63.0), (-29.6, cy + 3.0, 62.4)), ((-28.4, cy + 0.1, 64.6), (-29.7, cy + 2.7, 64.4)), ((-29.2, cy + 2.75, 61.8), (-29.2, cy + 2.55, 65.4)))):
        a.add("Wood", beam(np.array(u), np.array(v), 0.2, 0.22, 200 + k))


def tree(seed, h=7.0):
    """Gnarled tree without leaves: returns the bark and the ends of its twigs."""
    r = rng(seed)
    out, tips = [], []

    def grow(p, d, length, rad, depth):
        pts, q = [p], p
        n = 5 if depth == 0 else 4
        for _ in range(n):
            d = d + r.normal(0, 0.20 + 0.05 * depth, 3) + [0, 0.05 + 0.07 * depth, 0]
            d[1] = max(d[1], 0.62 if depth == 0 else 0.12 if depth < 3 else -0.4)
            d /= np.linalg.norm(d)
            q = q + d * length / n
            pts.append(q)
        end = rad * (0.62 if depth < 3 else 0.15)
        out.append(tube(pts, np.linspace(rad, end, n + 1), (10, 7, 5, 4)[depth], scale=1.1, tone=r.uniform(0.3, 0.7)))
        if depth == 3:
            tips.append(q)
            return
        for k in range(int(r.integers(2, 4)) + (depth == 0)):
            side = np.cross(d, r.normal(size=3))
            side /= np.linalg.norm(side)
            t = d * 0.55 + side * r.uniform(0.6, 1.0)
            at = pts[-1] if k < 2 else pts[-2]
            grow(at, t / np.linalg.norm(t), length * r.uniform(0.52, 0.78), end * r.uniform(0.7, 0.95), depth + 1)

    lean = r.normal(0, 0.16, 3)
    grow(np.array([0.0, -0.3, 0.0]), np.array([lean[0], 1.0, lean[2]]), h * 0.42, h * 0.040, 0)
    for k in range(6):
        g = k * 1.05 + r.uniform(-0.3, 0.3)
        c, s = math.cos(g), math.sin(g)
        w = h * 0.040
        out.append(tube([(0.2 * w * c, 0.75, 0.2 * w * s), (0.9 * w * c, 0.28, 0.9 * w * s), (2.4 * w * c, -0.02, 2.4 * w * s), (4.2 * w * c, -0.45, 4.2 * w * s)], [w * 0.5, w * 0.62, w * 0.42, w * 0.15], 6, scale=1.1))
    return merge(out), tips


def strewn(points, seed, size):
    """Leaves lying on the ground."""
    r = rng(seed)
    v, uv, c = [], [], []
    for p in points:
        s = r.uniform(*size)
        g = r.uniform(0, math.pi)
        tone = r.random()
        u0, v0, u1, v1 = LEAVES[int(r.integers(0, len(LEAVES)))]
        d = np.array([math.cos(g), 0, math.sin(g)])
        e = np.array([-d[2], 0, d[0]]) * s * (v1 - v0) * 1.15
        f = d * s * (u1 - u0) * 1.15
        curl = [np.array([0, r.uniform(0, 0.10), 0]) * s for _ in range(4)]
        v += [p - f - e + curl[0], p + f - e + curl[1], p + f + e + curl[2], p - f + e + curl[3]]
        uv += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        c += [(1, 0, 0, tone)] * 4
    k = len(v) // 4
    f = (np.arange(k)[:, None, None] * 4 + np.array([[0, 2, 1], [0, 3, 2]])[None]).reshape(-1, 3)
    return Mesh(np.array(v), f, np.tile([0.0, 1.0, 0.0], (len(v), 1)), np.array(uv), np.array(c))


def leafy(points, seed, size=(0.7, 1.2)):
    """Bunches of leaves at the ends of twigs: cards that hang in all directions."""
    r = rng(seed)
    v, uv, c = [], [], []
    for p in points:
        for _ in range(2):
            m = basis(r.uniform(0, 360), r.uniform(-60, 60), r.uniform(-40, 40))
            s = r.uniform(*size)
            u0, v0 = r.uniform(0, 0.4, 2)
            tone = r.random()
            for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                v.append(p + m @ np.array([x * s / 2, y * s / 2 - 0.1, 0]))
                uv.append((u0 + 0.3 * (x + 1), v0 + 0.3 * (1 - y)))
                c.append((r.uniform(0.7, 1), 0, 0.8, tone))
    k = len(v) // 4
    f = (np.arange(k)[:, None, None] * 4 + np.array([[0, 1, 2], [0, 2, 3]])[None]).reshape(-1, 3)
    n = np.tile([0.0, 1.0, 0.0], (len(v), 1))
    return Mesh(np.array(v), f, n, np.array(uv), np.array(c))


def tiles(points, size=14.0):
    """The points of every tile of the land, so that what is not seen is not drawn."""
    points = np.asarray(points)
    keys = np.floor(points[:, [0, 2]] / size).astype(int)
    for k in np.unique(keys, axis=0):
        yield points[(keys == k).all(1)], int(abs(k[0] * 31 + k[1])) + 5


def by_place(a, material, points, make):
    for some, seed in tiles(points):
        a.add(material, make(some, seed))


def meadow(a):
    """Grass and what stands in it: a dense lawn, drifts of taller growth along the walls and the rocks, and tufts in the joints of the forecourt."""
    r = rng(301)
    sheet = sowing.Sheet(*NEAR, lambda x, z: grown(x, z))
    level = lambda x, z: np.where((np.abs(x) < 14) & (z < 24), 0.0, sheet.read(x, z)[0])
    stones = sowing.Stones([m for _, material, m, _ in a.parts if material not in ("Ground", "Leaves")], level, (-44, 0), (34, 88))
    green = fertile(*np.meshgrid(*NEAR))
    rows = {kind: [] for kind in sowing.KINDS}

    def put(kind, x, y, z, size, east, south, high):
        rows[kind].append((x, y - 0.02, z, r.uniform(0, 2 * math.pi), size, east, south, 1.0, r.random(), np.clip(high, 0.65, 1.9) / 2))

    def places(cell, seed, least):
        x, z = sowing.scatter(-43, 33, 0.5, 87, cell, seed)
        rich = sheet.read(x, z, green)[0]
        y, east, south = sheet.read(x, z)
        low = (np.abs(x) < 14.3) & (z < 24.4) | (np.abs(x) < 6.3) & (z < 28.7)
        use = (rich > least) & (np.hypot(east, south) < 1.25) & (away(x, z) < 12) & ~low
        x, z = x[use], z[use]
        dp, _, _ = along_path(x, z)
        inner = np.maximum(PATH_HALF - dp, CAMP_RADIUS - np.hypot(x - CAMP[0], z - CAMP[2]))
        return zip(x, y[use], z, rich[use], east[use], south[use], smooth(1.5, 0.3, inner), clouds(x, z, 4.5, 79), clouds(x, z, 6.0, 80))

    # Where little grows it is short, so that the lawn runs out toward the bare ground instead of ending there.
    for x, y, z, rich, east, south, rim, drift, _ in places(0.19, 302, 0.1):
        if r.random() > (rich - 0.06) * 1.9 or stones.over(x, y, z):
            continue
        beside = stones.around(x, y, z, 0.24)
        size = (0.45 + 0.55 * smooth(0.15, 0.75, rich)) * r.uniform(0.8, 1.25) * (0.7 if 0 < beside < 0.3 else 1.0)
        put("Turf", x, y, z, size, east, south, r.uniform(0.75, 1.3) * (1.0 + 0.4 * rim + 0.35 * drift + 0.5 * float(clouds(x, z, 1.3, 82)) + (0.3 if beside > 0.3 else 0)))

    trees = np.array([(x, z) for x, z, *_ in TREES])
    for x, y, z, rich, east, south, rim, drift, bloom in places(0.46, 303, 0.55):
        if stones.over(x, y, z):
            continue
        beside = stones.around(x, y, z, 0.4) > 0.3
        if r.random() > rich * (0.02 + 0.42 * rim + 0.5 * max(drift - 0.12, 0) + (0.25 if beside else 0)):
            continue
        shade = np.hypot(*(trees - (x, z)).T).min() < 2.6
        chance = r.random()
        if shade or beside and drift < 0:
            kind = "Fern" if chance < 0.42 else "Arch"
        elif bloom > 0.22:
            kind = "Heather" if chance < 0.5 else "Arch" if chance < 0.85 else "Plume"
        else:
            kind = "Arch" if chance < 0.72 else "Plume" if chance < 0.93 else "Fern"
        put(kind, x, y, z, r.uniform(0.6, 1.05) * (1 + 0.2 * drift), east * 0.6, south * 0.6, r.uniform(0.8, 1.2))

    # The forecourt: along its walls, around the pillars and the fallen stones, and here and there in the joints.
    x, z = sowing.scatter(-13.5, 13.5, 0.3, 23.5, 0.17, 304)
    rim = np.minimum(13.25 - np.abs(x), np.minimum(z - 0.1, np.where(np.abs(x) < 6.3, 9.0, 23.3 - z)))      # nothing where one comes up the steps
    wild = clouds(x, z, 2.4, 81)
    for x, z, rim, wild in zip(x, z, rim, wild):
        beside = stones.around(x, 0.03, z, 0.2) > 0.12 and abs(x) > 4.6
        chance = 0.95 * math.exp(-max(rim, 0) / 0.36) * (0.75 + wild) + (0.55 * (0.7 + wild) if beside else 0) + (0.10 if wild > 0.36 and abs(x) > 4 else 0)
        if r.random() > chance or abs(x) < 3.6 and z < 2 or stones.over(x, 0.03, z):
            continue
        put("Turf", x, 0.0, z, r.uniform(0.34, 0.75), 0, 0, r.uniform(0.8, 1.5))
        if r.random() < 0.05:
            put("Arch" if r.random() < 0.7 else "Fern", x, 0.0, z, r.uniform(0.45, 0.8), 0, 0, 1.0)

    for kind, mesh in sowing.KINDS.items():
        for some, _ in tiles(np.array(rows[kind])):
            a.sow(kind, "Meadow", mesh, some)
    print("  sown:", ", ".join(f"{len(some)} {kind}" for kind, some in rows.items()))


def finish(a):
    """Gives every plant the light of the ground it stands on, once that is baked."""
    xs, zs = NEAR
    light = np.ones((len(zs), len(xs)))
    for m in a.near:
        light[np.round((m.v[:, 2] - zs[0]) * 2).astype(int), np.round((m.v[:, 0] - xs[0]) * 2).astype(int)] = m.c[:, 0]
    sheet = sowing.Sheet(xs, zs, lambda x, z: light)
    for _, rows in a.sown:
        rows[:, 7] = sheet.read(rows[:, 0], rows[:, 2])[0]


# Trees: x, z, height, with leaves or without. They stand at the foot of the rock.
TREES = [(-14.6, 9.6, 8.0, 1), (-14.7, 20.6, 9.0, 0), (-1.4, 33.6, 7.5, 1), (1.0, 42.4, 8.5, 0), (-7.4, 50.0, 9.0, 1), (-16.6, 49.6, 8.0, 0), (-29.8, 59.4, 9.0, 1), (-28.6, 69.4, 9.5, 1), (-22.6, 73.6, 8.0, 0), (-6.4, 27.4, 6.5, 0)]


def growth(a):
    """Trees, rocks and leaves."""
    r = rng(300)
    height = lambda x, z: grown(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)))
    for i, (x, z, h, leaves) in enumerate(TREES):
        y = float(height(x, z)[0])
        bark, tips = tree(310 + i, h)
        a.add("Bark", bark.move(x, y, z))
        if leaves:
            a.add("Leaves", leafy([t + [x, y, z] for t in tips if r.random() < 0.75], 330 + i))
    # Rocks: many small ones at the edges, crags higher up.
    rocks = []
    while len(rocks) < 190:
        x, z = r.uniform(-42, 30), r.uniform(1, 86)
        near = float(away(np.array([x]), np.array([z]))[0])
        if near < 0.45 or near > 13 or r.random() < near / 15 or (abs(x) < 15 and z < 25.5):
            continue
        s = r.uniform(0.35, 1.0) * (1 + near * 0.16) * (1.8 if r.random() < 0.12 and near > 2.5 else 1)
        if s * 0.62 > near + 0.25:
            continue
        m = boulder(s * r.uniform(1, 1.6), s * r.uniform(0.7, 1.2), s, 400 + len(rocks), 18, 24)
        rocks.append(m.rot(r.uniform(0, 360), r.uniform(-15, 15), 0).move(x, float(height(x, z)[0]) + s * 0.02, z))
    a.add("Mountain", rocks)
    # Leaves that the storm has blown together: drifts in the corners and under the trees, single ones everywhere.
    spots = [(r.uniform(-13, 13), r.uniform(1, 23), 1.1, 16) for _ in range(26)] + [(r.choice([-1, 1]) * r.uniform(12.2, 13.2), r.uniform(1, 23), 0.55, 26) for _ in range(20)]
    spots += [(r.uniform(6.5, 13) * r.choice([-1, 1]), 23.0, 0.4, 24) for _ in range(6)] + [(r.uniform(-3, 3), r.uniform(24.4, 28), 0.8, 12) for _ in range(6)]
    spots += [(CAMP[0] + q * math.cos(t), CAMP[2] + q * math.sin(t), 1.2, 18) for q, t in zip(r.uniform(3, 11.5, 40), r.uniform(0, 6.28, 40))]
    spots += [(x, z, 2.2, 46 if leaves else 8) for x, z, _, leaves in TREES] + [(q[0] + r.normal(0, 1), q[2] + r.normal(0, 1), 1.0, 9) for q in _path[1:] for _ in range(3)]
    p = np.concatenate([np.stack([r.normal(x, w, n), r.normal(z, w, n)], 1) for x, z, w, n in spots])
    x, z = p.T
    in_court = (np.abs(x) < 13.35) & (z < 23.35) & (z > 0.3)
    on_steps = (np.abs(x) < 5.4) & (z >= 24.0) & (z < 28.4)
    use = in_court | on_steps | ((away(x, z) < 0.05) & ~((np.abs(x) < 14.2) & (z < 28.6)))
    x, z, in_court, on_steps = x[use], z[use], in_court[use], on_steps[use]
    tread = np.floor((z - 24.0) / 4.4 * 9)
    y = np.where(in_court, 0.022, np.where(on_steps, -(tread + 0.5) * 1.6 / 9 + 0.025, height(x, z) + 0.03 + 0.15 * smooth(0.3, 0.8, fertile(x, z)))) + r.uniform(0, 0.025, len(x))
    by_place(a, "Leaves", np.stack([x, y, z], 1), lambda p, s: strewn(p, s, (0.60, 1.0)))


def ruin(a):
    """What the shaking of the mountain has thrown down."""
    r = rng(500)
    with a.at("After"):
        for i, (x0, x1, z0, z1, h) in enumerate(((-13.2, -9.2, 0.4, 2.4, 1.0), (9.4, 13.2, 0.4, 2.2, 0.8))):
            a.add("OuterBlocks", *rubble(x0, x1, z0, z1, 0, h, 510 + i, 13, (0.5, 1.2)))
            a.add("Rubble", mound(x0 - 0.4, x1 + 0.4, z0 - 0.4, z1 + 0.8, 0, 0.5, 515 + i, 12))
        a.add(*[("OuterBlocks" if k == 0 else v) for k, v in enumerate(debris(-13, 13, 0.6, 23, 0, 110, 520, (0.06, 0.24), free=lambda x, z: abs(x) < 2.0 and z > 3))])
        a.add("OuterStatue", chain(smooth_path([(10.6, 0.35, 1.6), (9.8, 0.24, 2.6), (8.9, 0.2, 3.2)], 4), 1.75, 1.05, 0.17, 9, 9))


def build(a):
    facade(a)
    cliff(a)
    masons_way.rock(a, "outside")
    a.put(masons_kit.mouth())
    ground_art(a)
    forecourt(a)
    stairs(a)
    way(a)
    camp(a)
    growth(a)
    meadow(a)
    ruin(a)
    fires(a, lambda p: (0.0, 0.5))
